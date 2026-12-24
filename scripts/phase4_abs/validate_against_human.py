"""ABS human-validation harness (prepared 2026-11-23; NOT run on real data — no valid independent human labels exist).

Implements the primary and secondary analyses of reports/phase4/ABS_HUMAN_VALIDATION_PROTOCOL_v1.md. It refuses to
run unless every gate in protocol §4 passes. It never refits, recalibrates or re-thresholds any ABS component.

Usage (repository root):
  python -I -B scripts/phase4_abs/validate_against_human.py --human-long FILE [FILE ...] \
      --reliability-json ROUND_ANALYSIS.json --out-dir NEW_DIR [--abs-table CSV] [--synthetic-test]
  --human-long        Phase 2 draft-0.5 long-format files (p2common_draft05.LONG_COLUMNS), pre-adjudication
  --reliability-json  ROUND_ANALYSIS.json (round_analysis_draft05.py) or alpha JSON of the SAME round and data
  --abs-table         ABS outputs per input group (default: built from models/phase4_abs_v1/run_20261122b; out-of-fold
                      predictions only)
  --synthetic-test    accept SYNTH_ rounds (tests only; outputs are labelled SYNTHETIC)

Gates (refusal = exit 2, nothing written):
  G1 provenance INDEPENDENT_HUMAN_BLIND and ai_tools_used NONE on every row (pending-declaration data refused)
  G2 round RELIABILITY (CALIBRATION/TRAINING rounds refused: their units served codebook development)
  G3 per construct: rule A2 passed in the reliability record for the same data (alpha >= 0.800, CI lower >= 0.667);
     a construct that fails is not used (reported as NOT VALIDATABLE)
  G4 >= 2 independent annotators per unit; reference = per-unit mean of annotators' scores
  G5 every unit maps to exactly one Phase 4 input group (representative_record_id in record_ids)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from abs_common import SEED  # noqa: E402

RUN = Path("models/phase4_abs_v1/run_20261122b")
INDEPENDENT = "INDEPENDENT_HUMAN_BLIND"
A2_POINT, A2_LOWER = 0.800, 0.667
LONG_REQUIRED = ["canonical_unit_id", "representative_record_id", "annotator_id", "annotation_round", "construct",
                 "value", "annotation_provenance", "ai_tools_used", "codebook_version"]
# Pre-specified ABS-output <-> human-construct pairs (protocol §5). Kind: 'rho' = Spearman with the per-unit mean;
# 'auc' = AUC of the ABS output for human mean > 0 (higher output = more of the construct).
PAIRS = [
    ("P1", "S_oof", "S_body", "rho", 1, "primary"),
    ("P2", "D_oof", "D", "auc", 1, "primary"),
    ("S1", "S_oof", "S_head", "rho", 1, "secondary"),
    ("S2", "D_oof", "D", "rho", 1, "secondary"),
    ("S3", "cos_headline_lead", "D", "auc", -1, "secondary"),
    ("S4", "sbert_cos_headline_lead", "D", "auc", -1, "secondary"),
    ("S5", "headline_device_count", "S_head", "rho", 1, "secondary"),
]
DISCRIMINANT = ["n_words"]            # protocol §6.3: association with body length should be weaker than with the target


class Refusal(Exception):
    pass


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def build_abs_table(run=RUN) -> pd.DataFrame:
    """One row per input group: record_ids, cluster, event, out-of-fold predictions, C3a and C4 outputs, n_words."""
    o = {}
    for c, f in (("S", "C1_sensationalism"), ("F", "C2_framing_intensity"), ("D", "C3_distortion_classifier")):
        o[c] = pd.read_csv(run / f / "oof_predictions.csv", dtype=str)
    units = pd.concat([pd.read_csv(run / f"units_{c}.csv", dtype=str) for c in "SFD"]).drop_duplicates("input_group_id")
    t = units[["input_group_id", "content_cluster_id", "event_id", "record_ids"]]
    for c in "SFD":
        t = t.merge(o[c][["input_group_id", "oof_prediction"]].rename(columns={"oof_prediction": f"{c}_oof"}), how="left", on="input_group_id")
    ali = pd.read_csv(run / "C3_alignment_proxy/alignment_scores.csv", dtype={"input_group_id": str})
    fmt = pd.read_csv(run / "C4_presentation_formatting/formatting_features.csv", dtype={"input_group_id": str})
    rs = pd.read_csv("models/phase5_rs_v1/run_20261123/rs_features.csv", dtype={"input_group_id": str})
    t = t.merge(ali[["input_group_id", "cos_headline_lead", "sbert_cos_headline_lead"]], how="left", on="input_group_id")
    t = t.merge(fmt[["input_group_id", "headline_device_count"]], how="left", on="input_group_id")
    t = t.merge(rs[["input_group_id", "n_words"]], how="left", on="input_group_id")
    for c in ["S_oof", "F_oof", "D_oof", "cos_headline_lead", "sbert_cos_headline_lead", "headline_device_count", "n_words"]:
        t[c] = pd.to_numeric(t[c], errors="coerce")
    return t


def load_human(paths, synthetic_ok=False) -> pd.DataFrame:
    frames = [pd.read_csv(p, dtype=str, keep_default_na=False) for p in paths]
    h = pd.concat(frames, ignore_index=True)
    miss = [c for c in LONG_REQUIRED if c not in h.columns]
    if miss:
        raise Refusal(f"human file lacks columns {miss}")
    bad = h[(h.annotation_provenance != INDEPENDENT) | (h.ai_tools_used != "NONE")]
    if len(bad):
        raise Refusal(f"G1: {len(bad)} rows are not {INDEPENDENT} with ai_tools_used NONE "
                      f"(found {sorted(set(bad.annotation_provenance))}, {sorted(set(bad.ai_tools_used))})")
    rounds = set(h.annotation_round)
    for r in rounds:
        base = r[6:] if r.startswith("SYNTH_") else r
        if r.startswith("SYNTH_") and not synthetic_ok:
            raise Refusal(f"G2: synthetic round {r} (use --synthetic-test only in tests)")
        if base != "RELIABILITY":
            raise Refusal(f"G2: round {r} is not a RELIABILITY round (calibration/training units served codebook development)")
    if len({r for r in rounds}) != 1:
        raise Refusal(f"G2: more than one round in the input: {sorted(rounds)}")
    h = h[h.value.str.strip() != ""].copy()
    h["value"] = pd.to_numeric(h.value, errors="raise")
    return h


def a2_passed(rel: dict) -> dict:
    """Map construct -> (passed, alpha, ci_lo) from ROUND_ANALYSIS.json / alpha JSON."""
    res = rel.get("alpha") or rel.get("results") or []
    out = {}
    for r in res:
        a, lo = r.get("alpha"), r.get("ci95_lo")
        ok = a is not None and lo is not None and not (isinstance(a, float) and np.isnan(a)) and a >= A2_POINT and lo >= A2_LOWER
        out[r["construct"]] = (bool(ok), a, lo)
    return out


def cluster_ci(stat, d, n_boot=1000, seed=SEED):
    keys = d.content_cluster_id.unique()
    idx = {k: np.where(d.content_cluster_id.to_numpy() == k)[0] for k in keys}
    rng = np.random.default_rng(seed)
    v = []
    for _ in range(n_boot):
        sel = np.concatenate([idx[keys[j]] for j in rng.integers(0, len(keys), len(keys))])
        x = stat(d.iloc[sel])
        if x is not None and not np.isnan(x):
            v.append(x)
    return (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5)), len(v)) if v else (np.nan, np.nan, 0)


def rho(d, a, b):
    if d[a].nunique() < 2 or d[b].nunique() < 2:
        return np.nan
    return float(spearmanr(d[a], d[b]).statistic)


def auc(d, a, b, sign):
    pos, neg = sign * d.loc[d[b] > 0, a].to_numpy(), sign * d.loc[d[b] == 0, a].to_numpy()
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    return float(mannwhitneyu(pos, neg).statistic / (len(pos) * len(neg)))


def run(a) -> dict:
    out = Path(a.out_dir)
    if out.exists():
        raise Refusal(f"output directory exists: {out}")
    h = load_human(a.human_long, synthetic_ok=a.synthetic_test)
    rel = json.loads(Path(a.reliability_json).read_text(encoding="utf-8"))
    if rel.get("provisional"):
        raise Refusal("G3: reliability record is PROVISIONAL (self-declarations not verified)")
    a2 = a2_passed(rel)
    abs_t = pd.read_csv(a.abs_table) if a.abs_table else build_abs_table()
    rec2grp = {}
    for _, r in abs_t.iterrows():
        for rid in str(r.record_ids).split(";"):
            if rid in rec2grp:
                raise Refusal(f"record {rid} in two input groups")
            rec2grp[rid] = r.input_group_id
    units = h.groupby("canonical_unit_id").representative_record_id.agg(lambda s: sorted(set(s)))
    if any(len(v) != 1 for v in units):
        raise Refusal("a unit has more than one representative_record_id")
    unmapped = [u for u, v in units.items() if v[0] not in rec2grp]
    if unmapped:
        raise Refusal(f"G5: {len(unmapped)} unit(s) do not map to a Phase 4 input group, e.g. {unmapped[:3]}")
    h["input_group_id"] = h.representative_record_id.map(rec2grp)
    results, status = [], {}
    for con in sorted(set(c for _, _, c, _, _, _ in PAIRS)):
        if con not in a2 or not a2[con][0]:
            status[con] = f"NOT VALIDATABLE: rule A2 not passed for {con} in the reliability record ({a2.get(con)})"
            continue
        hc = h[h.construct == con]
        per = hc.groupby("canonical_unit_id").agg(n_annot=("annotator_id", "nunique"), ref=("value", "mean"),
                                                   input_group_id=("input_group_id", "first"))
        low = per[per.n_annot < 2]
        if len(low):
            raise Refusal(f"G4: {len(low)} unit(s) of {con} have fewer than 2 independent annotators")
        status[con] = f"VALIDATABLE: A2 passed (alpha {a2[con][1]}, CI lower {a2[con][2]}); units {len(per)}"
        d0 = per.reset_index().merge(abs_t, on="input_group_id", how="left")
        # human-human ceiling: mean pairwise Spearman between annotators
        wide = hc.pivot_table(index="canonical_unit_id", columns="annotator_id", values="value")
        hh = [spearmanr(wide[x], wide[y], nan_policy="omit").statistic for i, x in enumerate(wide) for y in list(wide)[i + 1:]]
        for pid, out_col, c2, kind, sign, role in PAIRS:
            if c2 != con:
                continue
            d = d0[["canonical_unit_id", "ref", out_col, "content_cluster_id", "n_words"]].dropna()
            if kind == "rho":
                est = rho(d, out_col, "ref")
                lo, hi, nb = cluster_ci(lambda x: rho(x, out_col, "ref"), d)
            else:
                est = auc(d, out_col, "ref", sign)
                lo, hi, nb = cluster_ci(lambda x: auc(x, out_col, "ref", sign), d)
            disc = rho(d, out_col, "n_words")
            results.append({"pair": pid, "role": role, "abs_output": out_col, "human_construct": con, "statistic": kind,
                            "estimate": est, "ci95_lo": lo, "ci95_hi": hi, "valid_boot": nb, "n_units": len(d),
                            "n_clusters": d.content_cluster_id.nunique(),
                            "ci_lower_above_null": bool(lo > (0.5 if kind == "auc" else 0.0)) if not np.isnan(lo) else False,
                            "human_human_mean_pairwise_rho": float(np.nanmean(hh)) if hh else np.nan,
                            "discriminant_rho_with_body_length": disc})
    out.mkdir(parents=True)
    res = pd.DataFrame(results)
    res.to_csv(out / "VALIDATION_RESULTS.csv", index=False)
    summary = {"tool": Path(__file__).name, "tool_sha256": sha(__file__), "synthetic": bool(a.synthetic_test),
               "human_inputs": [{"path": str(p), "sha256": sha(p)} for p in a.human_long],
               "reliability_json": {"path": a.reliability_json, "sha256": sha(a.reliability_json)},
               "abs_table": a.abs_table or str(RUN), "construct_status": status, "results": results,
               "interpretation_rule": "protocol §8: estimates are criterion associations with a human reference; "
                                      "they are not construct validation by themselves"}
    (out / "VALIDATION_SUMMARY.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--human-long", nargs="+", required=True)
    ap.add_argument("--reliability-json", required=True)
    ap.add_argument("--abs-table")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--synthetic-test", action="store_true")
    a = ap.parse_args(argv)
    try:
        s = run(a)
    except Refusal as e:
        print(f"REFUSING: {e}")
        return 2
    print(json.dumps(s["construct_status"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
