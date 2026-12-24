"""Phase 2 submission-scope closure — verification outputs (2026-11-24).

Usage (repository root):  python -I -B scripts/phase2_submission_closure_20261124.py <NEW_OUTPUT_DIR>

Read-only. It writes only into a NEW directory.
A1/A2 (Stage 1 pilot, codebook draft-0.4) and A3/A4 (Calibration Round 1, draft-0.5) are kept SEPARATE and are
never pooled.

A1/A2 — independent recomputation from the returned workbooks, matched by item_id:
  * integrity: 40 items each, no duplicates, identical item sets; headline/body identical to the issued packet;
    scores equal to the earlier long file used by the 2026-11-21 pilot report
  * per construct (S_head, S_body, D): missingness, distributions, confusion matrix, exact and within-1 agreement,
    disagreement items with |difference|
  * Krippendorff's alpha, ordinal metric, two coders: implementation 1 = this script (coincidence-matrix formula,
    written independently); implementation 2 = scripts/phase2_v1_runC_krippendorff_alpha.py alpha() and
    alpha_pairwise() (self-test against Krippendorff's published example). The 95 % bootstrap CI is reproduced
    with that tool's bootstrap_ci (10,000 resamples, seed 20261121), with an independent percentile bootstrap as a
    check of magnitude.
  * Only the POOLED 40 items can be reproduced. The random/enriched strata are recorded only in
    PRIVATE_key_do_not_share.csv, which is not opened; the stratum figures of the pilot report (its primary
    random-sample n = 30) are therefore NOT independently reproduced here.
A3/A4 — the existing PROVISIONAL Calibration Round 1 results are read as recorded (hash-checked; not recomputed).
"""
import csv
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import openpyxl

R = Path.cwd()
P = R / "stage1_pilot_reliability"
CAL = R / "phase2_v1/09_calibration_round1/analysis_PROVISIONAL_20261124_A4_3dbb6e20"
INPUTS = {
    "A1_return": (P / "returned/A1_sumanth_2026-11-21.xlsx", "5f96eb84b02de0b4dfaf510605a6a877c08fc5f2869ca22f15f6c7f739c860ef"),
    "A2_return": (P / "returned/A2_vasanth_2026-11-21.xlsx", "0eb235838b2e1443cdba3b15f53c00dd41061cdcdd480ac1b8d499d343325c96"),
    "A1_issued_packet": (P / "annotation_packet_A1.xlsx", None),
    "A2_issued_packet": (P / "annotation_packet_A2.xlsx", None),
    "pilot_long_csv": (P / "reliability_pilot_01/pilot_annotations_long.csv", "40c386222158f4213d72de3238ce2b6985543c2af6f4a08289b7b0d7110d3e0c"),
    "pilot_report": (P / "reliability_pilot_01/PILOT_RELIABILITY_REPORT.md", None),
    "alpha_tool_v1": (R / "scripts/phase2_v1_runC_krippendorff_alpha.py", "e7816ba3ad736e7d0778eb08e33ab38ad774e3e1583050db6caf5445a953fb17"),
    "A3A4_round_analysis": (CAL / "analysis_all_units/ROUND_ANALYSIS.json", "0ac3439fda91b5dd"),
    "A3A4_disagreement_build_record": (R / "reports/Phase2/CAL1_DISAGREEMENT_REVIEW_20261124_v2/BUILD_RECORD.json", "0ae19412dce5eff4"),
    "frozen_dataset": (R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv", "3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7"),
}
CONSTRUCTS = ["S_head", "S_body", "D"]
# values reported by the 2026-11-21 pilot report, pooled 40 items (to be reproduced, not assumed)
REPORTED = {"S_head": (1.0000, 1.0000, 1.0000, 1.000, 1.000), "S_body": (0.8830, 0.7543, 0.9653, 0.850, 1.000),
            "D": (0.9190, 0.6914, 1.0000, 0.975, 1.000)}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p):
    wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    rows = list(wb["Items"].iter_rows(values_only=True))
    wb.close()
    hdr = list(rows[0])
    out, dup = {}, []
    for r in rows[1:]:
        rec = dict(zip(hdr, r))
        if rec.get("item_id") is None:
            continue
        if rec["item_id"] in out:
            dup.append(rec["item_id"])
        out[rec["item_id"]] = rec
    return hdr, out, dup


def as_int(v):
    if v is None or (isinstance(v, str) and not v.strip()):
        return None
    return int(float(v))


def alpha_ordinal_independent(pairs):
    """Krippendorff's alpha, ordinal metric, 2 coders, complete pairs (coincidence-matrix form, Krippendorff 2011)."""
    o = Counter()
    for a, b in pairs:
        o[(a, b)] += 1
        o[(b, a)] += 1
    n_c = Counter()
    for (c, _k), v in o.items():
        n_c[c] += v
    n = sum(n_c.values())
    cats = sorted(n_c)

    def d2(c, k):
        lo, hi = min(c, k), max(c, k)
        return (sum(n_c[g] for g in cats if lo <= g <= hi) - (n_c[c] + n_c[k]) / 2) ** 2

    Do = sum(v * d2(c, k) for (c, k), v in o.items()) / n
    De = sum(n_c[c] * n_c[k] * d2(c, k) for c in cats for k in cats) / (n * (n - 1))
    return float("nan") if De == 0 else 1 - Do / De


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    hashes = {}
    for k, (p, h) in INPUTS.items():
        hashes[k] = sha(p)
        if h and not hashes[k].startswith(h):
            sys.exit(f"STOP: input hash differs: {k}")
    spec = importlib.util.spec_from_file_location("ka", INPUTS["alpha_tool_v1"][0])
    KA = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(KA)
    checks = {}
    checks["alpha_tool_v1_selftest"] = bool(KA.selftest())
    h1, A1, d1 = load(INPUTS["A1_return"][0])
    h2, A2, d2_ = load(INPUTS["A2_return"][0])
    _, K1, _ = load(INPUTS["A1_issued_packet"][0])
    _, K2, _ = load(INPUTS["A2_issued_packet"][0])
    checks["A1_40_items"] = len(A1) == 40
    checks["A2_40_items"] = len(A2) == 40
    checks["no_duplicate_item_ids"] = not d1 and not d2_
    checks["identical_item_id_sets"] = set(A1) == set(A2)
    checks["same_issued_packet_for_A1_A2"] = hashes["A1_issued_packet"] == hashes["A2_issued_packet"]
    checks["headline_body_equal_issued_packet"] = all(A[i]["headline"] == K1[i]["headline"] and A[i]["body"] == K1[i]["body"]
                                                      for A in (A1, A2) for i in A) and set(K1) == set(A1)
    # equality with the long file used by the 2026-11-21 report (item_id = canonical_unit_id there)
    longv = {}
    meta_long = set()
    for r in csv.DictReader(open(INPUTS["pilot_long_csv"][0], encoding="utf-8")):
        longv[(r["canonical_unit_id"], r["annotator_id"], r["construct"])] = as_int(r["value"])
        meta_long.add((r["codebook_version"], r["annotation_round"], r["annotation_provenance"]))
    checks["workbook_scores_equal_pilot_long_csv"] = all(
        longv.get((i, a, c)) == as_int(W[i][c]) for a, W in (("A1", A1), ("A2", A2)) for i in W for c in CONSTRUCTS) and \
        len(longv) == 240
    summary, dis, conf = [], [], []
    rng = np.random.default_rng(20261121)
    for c in CONSTRUCTS:
        miss1 = sum(as_int(A1[i][c]) is None for i in A1)
        miss2 = sum(as_int(A2[i][c]) is None for i in A2)
        items = sorted(i for i in A1 if as_int(A1[i][c]) is not None and as_int(A2[i][c]) is not None)
        pairs = [(as_int(A1[i][c]), as_int(A2[i][c])) for i in items]
        exact = sum(a == b for a, b in pairs)
        within1 = sum(abs(a - b) <= 1 for a, b in pairs)
        a_ind = alpha_ordinal_independent(pairs)
        units = {i: [as_int(A1[i][c]), as_int(A2[i][c])] for i in items}
        a_tool = KA.alpha(units, "ordinal")
        a_pw = KA.alpha_pairwise(units, "ordinal")
        ci = KA.bootstrap_ci(units, "ordinal", n_boot=10000, seed=20261121)
        lo_t, hi_t = (ci[0], ci[1]) if isinstance(ci, (tuple, list)) else (ci.get("lo"), ci.get("hi"))
        bs = []
        keys = list(units)
        for _ in range(10000):
            sel = [units[keys[j]] for j in rng.integers(0, len(keys), len(keys))]
            v = alpha_ordinal_independent([(x, y) for x, y in sel])
            if not np.isnan(v):
                bs.append(v)
        lo_i, hi_i = np.percentile(bs, [2.5, 97.5])
        rep = REPORTED[c]
        reproduced = (abs(a_ind - rep[0]) < 5e-5 and abs(a_tool - a_ind) < 1e-12 and abs(lo_t - rep[1]) < 5e-5
                      and abs(hi_t - rep[2]) < 5e-5 and abs(exact / len(pairs) - rep[3]) < 5e-4)
        checks[f"{c}_reproduces_pilot_report_pooled"] = bool(reproduced)
        d1v = Counter(a for a, _ in pairs)
        d2v = Counter(b for _, b in pairs)
        summary.append({"pair": "A1/A2 (Stage 1 pilot, draft-0.4)", "construct": c, "items": 40, "pairable_items": len(pairs),
                        "missing_A1": miss1, "missing_A2": miss2, "exact_agreements": exact, "exact_agreement_rate": exact / len(pairs),
                        "within_1_agreements": within1, "within_1_rate": within1 / len(pairs), "disagreements": len(pairs) - exact,
                        "observed_values_A1": json.dumps(dict(sorted(d1v.items()))), "observed_values_A2": json.dumps(dict(sorted(d2v.items()))),
                        "kalpha_ordinal_independent_impl": round(a_ind, 6), "kalpha_ordinal_tool_coincidence": round(a_tool, 6),
                        "kalpha_ordinal_tool_pairwise": round(a_pw, 6),
                        "ci95_lo_tool_bootstrap_10000_seed20261121": round(lo_t, 4), "ci95_hi_tool_bootstrap": round(hi_t, 4),
                        "ci95_lo_independent_bootstrap": round(float(lo_i), 4), "ci95_hi_independent_bootstrap": round(float(hi_i), 4),
                        "independent_bootstrap_valid": len(bs),
                        "reproduces_2026-11-21_pilot_report_pooled_values": bool(reproduced),
                        "scope_note": "POOLED 40 items (random 30 + enriched 10); pilot report calls this not representative; "
                                      "its primary random-sample estimate is not reproduced here (strata only in private key)"})
        for i in items:
            a, b = as_int(A1[i][c]), as_int(A2[i][c])
            if a != b:
                dis.append({"item_id": i, "construct": c, "A1_score": a, "A2_score": b, "abs_difference": abs(a - b)})
        cats = [0, 1, 2, 3, 4]        # fixed columns for every construct (observed values are a subset)
        for x in cats:
            conf.append({"construct": c, "A1_score": x, **{f"A2_{y}": sum(1 for a, b in pairs if a == x and b == y) for y in cats}})
    checks["agreement_rates_match_researcher_preliminary"] = (
        [s["exact_agreements"] for s in summary] == [40, 34, 39])
    # A3/A4 as recorded (no recomputation)
    ra = json.loads(Path(INPUTS["A3A4_round_analysis"][0]).read_text(encoding="utf-8"))
    a34 = [{"pair": "A3/A4 (Calibration Round 1, draft-0.5; PROVISIONAL)", "construct": r["construct"], "metric": r["metric"],
            "units": r["pairable_units"], "kalpha": r["alpha"], "ci95_lo": r["ci95_lo"], "ci95_hi": r["ci95_hi"],
            "decision_as_recorded": r["decision"], "source": str(INPUTS["A3A4_round_analysis"][0].relative_to(R)),
            "note": "read as recorded (ledger CAL1-RES-01); not recomputed; not pooled with A1/A2"} for r in ra["alpha"]]
    checks["A3A4_results_present_8_constructs"] = len(a34) == 8 and ra.get("provisional") is True
    if not all(checks.values()):
        sys.exit(f"STOP: check failed {json.dumps(checks, indent=1)}")
    out.mkdir(parents=True, exist_ok=False)

    def wcsv(name, rows):
        with open(out / name, "x", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["item_id"])
            w.writeheader()
            w.writerows(rows)

    wcsv("A1_A2_AGREEMENT_SUMMARY.csv", summary)
    wcsv("A1_A2_DISAGREEMENT_ITEMS.csv", dis)
    wcsv("A1_A2_CONFUSION_MATRICES.csv", conf)
    wcsv("A3_A4_PROVISIONAL_CALIBRATION_RESULTS_AS_RECORDED.csv", a34)
    for k, (p, h) in INPUTS.items():
        checks[f"{k}_unchanged_after_run"] = sha(p) == hashes[k]
    rec = {"tool": Path(__file__).name, "tool_sha256": sha(__file__), "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "command": f"python -I -B scripts/{Path(__file__).name} {out.as_posix()}",
           "inputs": {k: {"path": str(p.relative_to(R)), "sha256": hashes[k]} for k, (p, _h) in INPUTS.items()},
           "not_opened": ["stage1_pilot_reliability/PRIVATE_key_do_not_share.csv"],
           "A1A2_long_file_metadata": sorted(map(list, meta_long)),
           "A1A2_workbook_headers": {"A1": h1, "A2": h2},
           "checks": checks,
           "limitations": ["pooled 40 items only; stratum-level pilot figures not reproduced (strata in private key)",
                           "A1/A2 provenance researcher-reported; metadata discrepancy unresolved (pilot report)",
                           "A1/A2 used draft-0.4 (never approved); no pre-fixed threshold; pilot units excluded from formal reliability by protocol",
                           "independent bootstrap uses a different RNG stream; it checks the magnitude, not the exact CI"],
           "outputs": {f.name: sha(f) for f in sorted(out.iterdir())}}
    (out / "BUILD_RECORD_metrics.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
    print(json.dumps(checks, indent=1))
    for s in summary:
        print({k: s[k] for k in ("construct", "exact_agreements", "exact_agreement_rate", "kalpha_ordinal_independent_impl",
                                 "kalpha_ordinal_tool_coincidence", "kalpha_ordinal_tool_pairwise", "ci95_lo_tool_bootstrap_10000_seed20261121",
                                 "ci95_hi_tool_bootstrap", "ci95_lo_independent_bootstrap", "ci95_hi_independent_bootstrap")})
    print("disagreement items:", len(dis))


if __name__ == "__main__":
    main()
