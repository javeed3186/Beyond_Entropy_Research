"""Phase 4 ABS v1 — run all components, evaluations and audits.
Run from the repository root:
    python -I -B scripts/phase4_abs/run_phase4_abs.py OUT_DIR [--sbert SBERT_CSV]
OUT_DIR must not exist. Inputs are read only. All results are EXPERIMENTAL — NOT VALIDATED (see abs_common.py)."""
import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
import pandas as pd
from scipy.stats import kruskal, spearmanr

import abs_common as A
import abs_components as K


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir"); ap.add_argument("--sbert", help="CSV from comp_d_sbert.py (optional)")
    a = ap.parse_args()
    out = A.mkdir_new(a.out_dir)
    started = datetime.now(timezone.utc).isoformat()
    df = A.load_records()
    summary = {"eligible_records": int(len(df)), "input_groups": int(df.input_group_id.nunique()),
               "content_clusters": int(df.content_cluster_id.nunique()),
               "input_groups_spanning_events": int((df.groupby("input_group_id").event_id.nunique() > 1).sum())}
    units = {}
    for c in A.CONSTRUCTS:
        u, x = A.build_units(df, c)
        units[c] = u
        A.write_csv(out / f"units_{c}.csv", u.drop(columns=["headline", "body"]))
        A.write_csv(out / f"excluded_units_{c}.csv", x if len(x) else pd.DataFrame(columns=["input_group_id", "reason"]))
        summary[f"units_{c}"] = int(len(u)); summary[f"excluded_{c}"] = int(len(x))
        summary[f"label_distribution_{c}"] = {str(k): int(v) for k, v in u.label.value_counts().sort_index().items()}
    results, import_joblib = {}, __import__("joblib")
    # ---- C1, C2, C3-supervised ----------------------------------------------------------------------------------
    for c, comp in (("S", "C1_sensationalism"), ("F", "C2_framing_intensity"), ("D", "C3_distortion_classifier")):
        u = units[c]; d = A.mkdir_new(out / comp)
        folds, oof, base, loeo = K.evaluate_supervised(u)
        pred = u[["input_group_id", "content_cluster_id", "event_id", "representative_record_id", "label"]].copy()
        pred["fold"], pred["oof_prediction"], pred["majority_baseline"] = folds, oof, base
        A.write_csv(d / "oof_predictions.csv", pred); A.write_csv(d / "leave_one_event_out.csv", loeo)
        m = {"model": A.metrics(u.label, oof), "majority_baseline": A.metrics(u.label, base),
             "model_ci": A.cluster_bootstrap_ci(u.label, oof, u.content_cluster_id),
             "evaluation": "5-fold CV grouped by content cluster (no cluster in two folds); hyperparameters fixed a priori; "
                           "not event-held-out (see leave_one_event_out.csv)", "status": A.PROVENANCE_NOTE}
        A.write_json(d / "metrics.json", m)
        final = K.TextClassifier().fit(u.headline, u.body, u.label)
        import_joblib.dump(final.model, d / "final_model_all_units.joblib")
        results[comp] = {"n": m["model"]["n"], "accuracy": m["model"]["accuracy"],
                         "macro_f1": m["model"]["macro_f1_present_classes"], "qwk": m["model"]["quadratic_weighted_kappa"],
                         "macro_f1_ci95": m["model_ci"]["macro_f1_ci95"], "qwk_ci95": m["model_ci"]["qwk_ci95"],
                         "baseline_accuracy": m["majority_baseline"]["accuracy"], "baseline_macro_f1": m["majority_baseline"]["macro_f1_present_classes"],
                         "loeo_mean_macro_f1": float(loeo.macro_f1_present_classes.mean()) if len(loeo) else None,
                         "loeo_events": len(loeo)}
    # ---- C3 alignment proxy (label-free) and its association with v0 D ------------------------------------------
    u = units["D"]; d = A.mkdir_new(out / "C3_alignment_proxy")
    al = K.LexicalAlignment().fit(u.headline, u.body)
    sc = al.score(u.headline, u.body); sc.insert(0, "input_group_id", u.input_group_id.values)
    sc["D_label"] = u.label.values; sc["content_cluster_id"] = u.content_cluster_id.values
    if a.sbert:
        sb = pd.read_csv(a.sbert); sc = sc.merge(sb, on="input_group_id", how="left", validate="one_to_one")
        if sc.filter(like="sbert").isna().any().any():
            raise A.ABSError("SBERT file does not cover every D unit")
    A.write_csv(d / "alignment_scores.csv", sc)
    from sklearn.metrics import roc_auc_score
    assoc = {}
    for col in [c for c in sc.columns if c.startswith(("cos_", "sbert_cos"))]:
        rho, p = spearmanr(sc[col], sc.D_label)
        y = (sc.D_label >= 1).astype(int); auc = roc_auc_score(y, -sc[col])            # lower similarity -> misaligned
        rng = np.random.default_rng(A.SEED); cl = sc.content_cluster_id.to_numpy(); uc = np.unique(cl)
        idx = {c: np.where(cl == c)[0] for c in uc}; boots = []
        for _ in range(1000):
            s = np.concatenate([idx[c] for c in rng.choice(uc, len(uc), replace=True)])
            if y.iloc[s].nunique() == 2:
                boots.append(roc_auc_score(y.iloc[s], -sc[col].iloc[s]))
        assoc[col] = {"spearman_rho_with_D": float(rho), "spearman_p": float(p), "auc_D_ge1_vs_0": float(auc),
                      "auc_ci95_cluster_bootstrap": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
                      "n": int(len(sc)), "n_D_ge1": int(y.sum())}
    A.write_json(d / "association_with_v0_D.json", {"associations": assoc, "status":
        "EXPERIMENTAL — similarity proxy; association with AI-assisted D labels, not validation against human labels"})
    results["C3_alignment_proxy"] = assoc
    # ---- C4 formatting (label-free) and its association with v0 S ---------------------------------------------
    u = units["S"]; d = A.mkdir_new(out / "C4_presentation_formatting")
    ff = pd.DataFrame([K.formatting_features(h, b) for h, b in zip(u.headline, u.body)])
    ff.insert(0, "input_group_id", u.input_group_id.values); ff["S_label"] = u.label.values
    A.write_csv(d / "formatting_features.csv", ff)
    fa = {}
    for col in [c for c in ff.columns if c not in ("input_group_id", "S_label")]:
        if ff[col].nunique() < 2:
            fa[col] = {"note": "no variation", "nonzero_units": int((ff[col] != 0).sum())}; continue
        rho, p = spearmanr(ff[col], ff.S_label)
        fa[col] = {"spearman_rho_with_S": float(rho), "spearman_p": float(p), "nonzero_units": int((ff[col] != 0).sum())}
    groups = [ff.loc[ff.S_label == s, "headline_device_count"] for s in sorted(ff.S_label.unique()) if (ff.S_label == s).sum() >= 5]
    H, p = kruskal(*groups)
    A.write_json(d / "association_with_v0_S.json", {"features": fa, "device_count_kruskal_by_S": {"H": float(H), "p": float(p)},
                 "status": "EXPERIMENTAL — presentation features, not engagement; association with AI-assisted S only"})
    results["C4_presentation_formatting"] = {k: v for k, v in fa.items() if "spearman_rho_with_S" in v}
    # ---- component redundancy (WP4) ------------------------------------------------------------------------
    j = units["S"][["input_group_id", "label"]].rename(columns={"label": "S"}) \
        .merge(units["F"][["input_group_id", "label"]].rename(columns={"label": "F"}), on="input_group_id") \
        .merge(units["D"][["input_group_id", "label"]].rename(columns={"label": "D"}), on="input_group_id") \
        .merge(sc[["input_group_id", "cos_headline_lead"]], on="input_group_id") \
        .merge(ff[["input_group_id", "headline_device_count"]], on="input_group_id")
    corr = j.drop(columns="input_group_id").corr(method="spearman")
    A.write_csv(out / "component_spearman_correlations.csv", corr.reset_index().rename(columns={"index": "variable"}))
    # ---- leakage audit -------------------------------------------------------------------------------------
    leak = {}
    for c in A.CONSTRUCTS:
        p = pd.read_csv(out / ({"S": "C1_sensationalism", "F": "C2_framing_intensity", "D": "C3_distortion_classifier"}[c]) / "oof_predictions.csv")
        leak[c] = {"clusters_in_multiple_folds": int((p.groupby("content_cluster_id").fold.nunique() > 1).sum()),
                   "duplicate_input_groups": int(p.input_group_id.duplicated().sum()),
                   "units_without_prediction": int((p.oof_prediction < 0).sum())}
    A.write_json(out / "leakage_audit.json", {"per_construct": leak, "input_groups_spanning_events": summary["input_groups_spanning_events"],
                 "loeo": "held-out event clusters checked against training clusters in evaluate_supervised (refuses on overlap)",
                 "post_hoc_selection": "the Phase 4 S eligibility register (defined after the error review) is NOT used; "
                                       "eligibility = frozen Phase 2 decision of 2026-10-25"})
    import sklearn, scipy
    manifest = {"started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(), "seed": A.SEED,
                "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                "scikit_learn": sklearn.__version__, "scipy": scipy.__version__,
                "inputs": {str(A.DATA.relative_to(A.ROOT)): A.sha256_file(A.DATA), str(A.TEXTS.relative_to(A.ROOT)): A.sha256_file(A.TEXTS),
                           "scripts/reconcile_phase4_labels.py": A.sha256_file(A.RECONCILE),
                           **({str(Path(a.sbert)): A.sha256_file(a.sbert)} if a.sbert else {})},
                "code": {p.name: A.sha256_file(p) for p in sorted(HERE.glob("*.py"))},
                "decisions": "P4-01 exploratory YES; components only, no composite; v0 constructs; 9-event pool (researcher, 2026-11-22)",
                "summary": summary, "results": results, "status": A.PROVENANCE_NOTE}
    A.write_json(out / "RUN_MANIFEST.json", manifest)
    print(json.dumps({"summary": summary, "results": results}, indent=1, default=str))


if __name__ == "__main__":
    main()
