"""Phase 6 exploratory analyses — implements reports/phase6/PHASE6_ANALYSIS_PLAN_v1.md exactly (EXPLORATORY ONLY).
Run from the repository root:  python -I -B scripts/phase6/run_phase6_exploratory.py OUT_DIR
Stops if any prerequisite (plan §0) fails. Inputs read only; OUT_DIR must not exist."""
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase4_abs"))
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import abs_common as A
import abs_components as K

R = A.ROOT
PLAN = R / "reports/phase6/PHASE6_ANALYSIS_PLAN_v1.md"
PLAN_SHA = "3ddd03e0823700957f2f4669d415b0c0a0ce87d12a523b951375c5053625df04"
P4 = R / "models/phase4_abs_v1/run_20261122b"
P5 = R / "models/phase5_rs_v1/run_20261123"
A3_SHA = "1bf9b7800cbf69a591e2968defe578f61b740b62dab5609a8ec22edfc422b069"
# The preserved A3 return is identified by its SHA-256 (the file was renamed outside the pipeline on 2026-11-23;
# content unchanged). Exactly one .xlsx in returned_ORIGINAL/A3 must carry this hash.
_A3_DIR = R / "phase2_v1/09_calibration_round1/returned_ORIGINAL/A3"
_A3_MATCH = [p for p in sorted(_A3_DIR.glob("*.xlsx")) if A.sha256_file(p) == A3_SHA]
A3 = _A3_MATCH[0] if len(_A3_MATCH) == 1 else _A3_DIR / "MISSING_OR_AMBIGUOUS.xlsx"
KEY = R / "phase2_v1/09_calibration_round1/RESEARCHER_ONLY_CONFIDENTIAL/ITEM_KEY_CALIBRATION_1.csv"
SEED, NBOOT = 20261122, 1000
LABEL = "EXPLORATORY — not confirmatory; ABS outputs and RS features are not validated"
ABS_COLS = ["S_oof", "F_oof", "D_oof", "cos_headline_lead", "sbert_cos_headline_lead", "headline_device_count"]
RS_COLS = ["mean_words_per_sentence", "attribution_verbs_per_1k_words", "according_to_per_1k_words", "quoted_spans_per_1k_words",
           "attributed_sentence_share", "named_attribution_sentence_share", "numeric_sentence_share", "hedged_sentence_share",
           "causal_connectives_per_1k_words", "contrastive_connectives_per_1k_words", "inferential_connectives_per_1k_words"]
sha = A.sha256_file
checks = {}


def require(name, ok, detail=""):
    checks[name] = {"pass": bool(ok), "detail": detail}
    if not ok:
        raise SystemExit(f"STOP: prerequisite {name} failed: {detail}")


def boot_spearman(df, cols_x, cols_y, clusters, n=NBOOT, seed=SEED):
    """Content-cluster bootstrap of the Spearman correlation matrix (pairwise complete); returns {(x, y): [lo, hi]}."""
    rng = np.random.default_rng(seed); cl = clusters.to_numpy(); uc = np.unique(cl)
    idx = {c: np.where(cl == c)[0] for c in uc}; sub = df[cols_x + cols_y].to_numpy(dtype=float)
    store = {(x, y): [] for x in cols_x for y in cols_y}
    for _ in range(n):
        s = np.concatenate([idx[c] for c in rng.choice(uc, len(uc), replace=True)])
        m = pd.DataFrame(sub[s], columns=cols_x + cols_y).corr(method="spearman")
        for x in cols_x:
            for y in cols_y:
                v = m.at[x, y]
                if not np.isnan(v):
                    store[(x, y)].append(v)
    return {k: ([float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else [np.nan, np.nan]) for k, v in store.items()}


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (m - r) * p[i])); adj[i] = run
    return adj


def assoc_table(df, label):
    rows = []
    ci = boot_spearman(df, ABS_COLS, RS_COLS, df.content_cluster_id)
    for x, y in product(ABS_COLS, RS_COLS):
        d = df[[x, y]].dropna()
        rho, p = spearmanr(d[x], d[y]) if d[x].nunique() > 1 and d[y].nunique() > 1 else (np.nan, np.nan)
        rows.append({"analysis": label, "abs_indicator": x, "rs_feature": y, "n": len(d), "spearman_rho": rho,
                     "ci95_lo": ci[(x, y)][0], "ci95_hi": ci[(x, y)][1], "p_asymptotic": p})
    t = pd.DataFrame(rows)
    ok = t.p_asymptotic.notna()
    t.loc[ok, "p_holm_66"] = holm(t.loc[ok, "p_asymptotic"])
    return t


def main():
    out = A.mkdir_new(sys.argv[1])
    # ---- §0 prerequisites -------------------------------------------------------------------------------------
    require("P1_plan_hash", sha(PLAN) == PLAN_SHA, sha(PLAN))
    require("P2_dataset", sha(A.DATA) == A.DATA_SHA256)
    m4 = json.load(open(P4 / "RUN_MANIFEST.json")); m5 = json.load(open(P5 / "RUN_MANIFEST.json"))
    require("P2_phase4_run", A.DATA_SHA256 in m4["inputs"].values(), "Phase 4 manifest lists the frozen dataset hash")
    require("P2_phase5_spec", m5["spec"]["sha256"].startswith("03c2df70"))
    rs = pd.read_csv(P5 / "rs_features.csv", dtype={"representative_record_id": str})
    oof = {c: pd.read_csv(P4 / d / "oof_predictions.csv") for c, d in
           (("S", "C1_sensationalism"), ("F", "C2_framing_intensity"), ("D", "C3_distortion_classifier"))}
    al = pd.read_csv(P4 / "C3_alignment_proxy/alignment_scores.csv"); fm = pd.read_csv(P4 / "C4_presentation_formatting/formatting_features.csv")
    keys = [rs.input_group_id, al.input_group_id, fm.input_group_id] + [o.input_group_id for o in oof.values()]
    require("P3_keys_unique", all(not k.duplicated().any() for k in keys))
    require("P3_keys_known", all(set(k) <= set(rs.input_group_id) for k in keys))
    require("P4_oof_only", all("oof_prediction" in o.columns for o in oof.values()), "using oof_prediction columns")
    require("P5_A3_hash", len(_A3_MATCH) == 1, f"exactly one file in returned_ORIGINAL/A3 with SHA-256 {A3_SHA[:12]}…: {[p.name for p in _A3_MATCH]}")
    df = rs.copy()
    for c, o in oof.items():
        df = df.merge(o[["input_group_id", "oof_prediction", "label", "fold"]].rename(
            columns={"oof_prediction": f"{c}_oof", "label": f"{c}_v0", "fold": f"{c}_fold"}), on="input_group_id", how="left")
    df = df.merge(al[["input_group_id", "cos_headline_lead", "sbert_cos_headline_lead"]], on="input_group_id", how="left")
    df = df.merge(fm[["input_group_id", "headline_device_count"]], on="input_group_id", how="left")
    A.write_csv(out / "analysis_dataset.csv", df)
    # ---- 6.1 associations ---------------------------------------------------------------------------------------
    t61 = assoc_table(df, "6.1 main (input groups)")
    # ---- 6.4 robustness ------------------------------------------------------------------------------------------
    df["_rid"] = pd.to_numeric(df.representative_record_id)
    cl_level = df.sort_values("_rid").groupby("content_cluster_id", as_index=False).first()
    t64a = assoc_table(cl_level, "6.4a content-cluster level")
    t64b = assoc_table(df[df.n_words >= 100], "6.4b n_words >= 100")
    ev = []
    single = df[~df.event_id.str.contains(";")]
    for e, g in single.groupby("event_id"):
        if len(g) < 20:
            continue
        for x, y in product(ABS_COLS, RS_COLS):
            d = g[[x, y]].dropna()
            rho = spearmanr(d[x], d[y])[0] if len(d) > 2 and d[x].nunique() > 1 and d[y].nunique() > 1 else np.nan
            ev.append({"event_id": e, "abs_indicator": x, "rs_feature": y, "n": len(d), "spearman_rho": rho})
    ev = pd.DataFrame(ev)
    evs = ev.groupby(["abs_indicator", "rs_feature"]).spearman_rho.agg(events="count", median="median", min="min", max="max").reset_index()
    allt = pd.concat([t61, t64a, t64b])
    A.write_csv(out / "6_1_and_6_4_associations.csv", allt); A.write_csv(out / "6_4c_event_stability_per_event.csv", ev)
    A.write_csv(out / "6_4c_event_stability_summary.csv", evs)
    key = ["abs_indicator", "rs_feature"]
    m = t61.merge(t64a[key + ["spearman_rho", "ci95_lo", "ci95_hi"]], on=key, suffixes=("", "_cl")) \
           .merge(t64b[key + ["spearman_rho", "ci95_lo", "ci95_hi"]], on=key, suffixes=("", "_short"))
    excl0 = lambda lo, hi: (lo > 0) | (hi < 0)
    m["stable"] = (excl0(m.ci95_lo, m.ci95_hi) & excl0(m.ci95_lo_cl, m.ci95_hi_cl) & excl0(m.ci95_lo_short, m.ci95_hi_short)
                   & (np.sign(m.spearman_rho) == np.sign(m.spearman_rho_cl)) & (np.sign(m.spearman_rho) == np.sign(m.spearman_rho_short)))
    A.write_csv(out / "6_1_stability_classification.csv", m)
    # ---- 6.2 input ablation --------------------------------------------------------------------------------------
    recs = A.load_records(); abl = []
    for c in ("S", "F", "D"):
        u, _ = A.build_units(recs, c)
        folds = A.cluster_folds(u.content_cluster_id)
        ref = oof[c].set_index("input_group_id").loc[u.input_group_id]
        require(f"6.2_{c}_identical_folds", (ref.fold.to_numpy() == folds).all())
        preds = {"headline+body": ref.oof_prediction.to_numpy()}
        for name, txt in (("headline_only", list(u.headline)), ("body_only", list(u.body))):
            p = np.full(len(u), -1)
            for f in range(5):
                tr, te = folds != f, folds == f
                mdl = K.TextClassifier().model
                mdl.fit([t for t, k in zip(txt, tr) if k], list(u.label[tr]))
                p[te] = mdl.predict([t for t, k in zip(txt, te) if k])
            preds[name] = p
        y = u.label.to_numpy(); clus = u.content_cluster_id.to_numpy(); uc = np.unique(clus); idx = {q: np.where(clus == q)[0] for q in uc}
        from sklearn.metrics import cohen_kappa_score, f1_score
        mf = lambda yy, pp: f1_score(yy, pp, labels=sorted(set(yy.tolist())), average="macro", zero_division=0)
        qw = lambda yy, pp: cohen_kappa_score(yy, pp, weights="quadratic", labels=A.LABELS) if len(set(yy) | set(pp)) > 1 else np.nan
        for name, p in preds.items():
            mm = A.metrics(y, p)
            row = {"component": c, "variant": name, "n": len(y), "accuracy": mm["accuracy"], "macro_f1": mm["macro_f1_present_classes"],
                   "qwk": mm["quadratic_weighted_kappa"]}
            if name != "headline+body":
                rng = np.random.default_rng(SEED); dmf, dqw = [], []
                for _ in range(NBOOT):
                    s = np.concatenate([idx[q] for q in rng.choice(uc, len(uc), replace=True)])
                    dmf.append(mf(y[s], p[s]) - mf(y[s], preds["headline+body"][s]))
                    a_, b_ = qw(y[s], p[s]), qw(y[s], preds["headline+body"][s])
                    if not (np.isnan(a_) or np.isnan(b_)):
                        dqw.append(a_ - b_)
                row.update({"diff_macro_f1_vs_ref": row["macro_f1"] - A.metrics(y, preds["headline+body"])["macro_f1_present_classes"],
                            "diff_macro_f1_ci95": [float(np.percentile(dmf, 2.5)), float(np.percentile(dmf, 97.5))],
                            "diff_qwk_vs_ref": row["qwk"] - A.metrics(y, preds["headline+body"])["quadratic_weighted_kappa"],
                            "diff_qwk_ci95": [float(np.percentile(dqw, 2.5)), float(np.percentile(dqw, 97.5))]})
            abl.append(row)
    A.write_csv(out / "6_2_input_ablation.csv", pd.DataFrame(abl))
    # ---- 6.3 error analysis ----------------------------------------------------------------------------------------
    ea = []
    df["len_tertile"] = pd.qcut(df.n_words, 3, labels=["short", "medium", "long"])
    df["syndicated"] = np.where(df.n_records > 1, "syndicated (n_records>1)", "single record")
    for c in ("S", "F", "D"):
        d = df.dropna(subset=[f"{c}_v0"]).copy(); d["err"] = d[f"{c}_oof"] - d[f"{c}_v0"]
        for facet in ("true_class", "event_id", "len_tertile", "syndicated"):
            col = f"{c}_v0" if facet == "true_class" else facet
            for lev, g in d.groupby(col, observed=True):
                if facet == "event_id" and (len(g) < 20 or ";" in str(lev)):
                    continue
                ea.append({"component": c, "facet": facet, "level": str(int(lev)) if facet == "true_class" else str(lev), "n": len(g),
                           "discrepancy_rate": float((g.err != 0).mean()), "over_prediction_rate": float((g.err > 0).mean()),
                           "under_prediction_rate": float((g.err < 0).mean()), "mean_signed_error": float(g.err.mean())})
    A.write_csv(out / "6_3a_error_analysis_vs_v0_labels.csv", pd.DataFrame(ea))
    # 6.3b / 6.3c: provisional A3 reference (40 units)
    import openpyxl
    ws = openpyxl.load_workbook(A3, read_only=True)["Items"]; rows = list(ws.iter_rows(values_only=True)); h = rows[0]
    a3 = pd.DataFrame([dict(zip(h, r)) for r in rows[1:41]])[["item_id", "S_head", "S_body", "D"]]
    k = pd.read_csv(KEY, dtype=str); k = k[k.annotator_id == "A3"][["item_id", "canonical_unit_id", "representative_record_id"]]
    rid2ig = dict(zip(recs.record_id, recs.input_group_id))
    a3 = a3.merge(k, on="item_id", how="left"); a3["input_group_id"] = a3.representative_record_id.map(rid2ig)
    require("6.3b_mapping_complete", a3.input_group_id.notna().all() and len(a3) == 40)
    j = a3.merge(df[["input_group_id", "S_oof", "D_oof", "S_v0", "D_v0", "cos_headline_lead", "headline_device_count"]], on="input_group_id", how="left")
    A.write_csv(out / "6_3bc_A3_unit_level_all_40.csv", j)
    pairs = [("6.3b", "S_oof", "S_body"), ("6.3b", "S_oof", "S_head"), ("6.3b", "D_oof", "D"), ("6.3b", "cos_headline_lead", "D"),
             ("6.3b", "headline_device_count", "S_head"), ("6.3c", "S_v0", "S_body"), ("6.3c", "D_v0", "D")]
    cmp, xt = [], []
    for part, x, y in pairs:
        d = j[[x, y]].dropna()
        nonmodal = lambda s: int((s != s.mode().iloc[0]).sum()) if len(s) else 0
        est = nonmodal(d[x]) >= 5 and nonmodal(d[y]) >= 5
        rho = spearmanr(d[x], d[y])[0] if est else np.nan
        cmp.append({"part": part, "x": x, "y_A3": y, "n": len(d), "nonmodal_x": nonmodal(d[x]), "nonmodal_y": nonmodal(d[y]),
                    "spearman_rho": rho, "status": "estimated" if est else "not estimable (< 5 non-modal values)",
                    "exact_equal_share": float((d[x] == d[y]).mean()) if x != "cos_headline_lead" else np.nan})
        if x != "cos_headline_lead":
            ct = pd.crosstab(d[x], d[y]); ct.index.name = x; ct.columns.name = y
            for (i, cc), v in ct.stack().items():
                xt.append({"part": part, "x": x, "y_A3": y, "x_value": i, "A3_value": cc, "count": int(v)})
    A.write_csv(out / "6_3bc_A3_comparisons.csv", pd.DataFrame(cmp)); A.write_csv(out / "6_3bc_A3_crosstabs.csv", pd.DataFrame(xt))
    # ---- manifest ---------------------------------------------------------------------------------------------------
    import sklearn, scipy
    A.write_json(out / "RUN_MANIFEST.json", {
        "label": LABEL, "plan": {"path": str(PLAN.relative_to(R)), "sha256": PLAN_SHA}, "prerequisites": checks,
        "inputs": {"phase4_run": str(P4.relative_to(R)), "phase5_run": str(P5.relative_to(R)), "A3_return": A3_SHA,
                   "dataset": A.DATA_SHA256, "item_key": sha(KEY)},
        "code": {"run_phase6_exploratory.py": sha(Path(__file__)), "abs_common.py": sha(HERE.parent / "phase4_abs/abs_common.py"),
                 "abs_components.py": sha(HERE.parent / "phase4_abs/abs_components.py")},
        "seed": SEED, "n_boot": NBOOT, "python": platform.python_version(), "sklearn": sklearn.__version__, "scipy": scipy.__version__,
        "finished_utc": datetime.now(timezone.utc).isoformat()})
    print("done; prerequisites:", {k: v["pass"] for k, v in checks.items()})


if __name__ == "__main__":
    main()
