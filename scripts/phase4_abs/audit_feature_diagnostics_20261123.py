"""Phase 4 ABS feature-level audit diagnostics (2026-11-23). Read-only; descriptive; no model is refitted.

Usage (repository root):  python -I -B scripts/phase4_abs/audit_feature_diagnostics_20261123.py <NEW_OUTPUT_DIR>

For every ABS output of the authoritative run models/phase4_abs_v1/run_20261122b (C1/C2/C3b out-of-fold predictions,
C3a similarity values, every C4 formatting feature):
  * distribution: n, distinct values, share at the modal value, share non-zero
  * length confounding: Spearman rho with body length (n_words, Phase 5 run) and headline length (headline_words),
    95 % CI by content-cluster bootstrap (1,000 resamples, seed 20261122)
  * event dependence: eta^2_H of a Kruskal-Wallis test across single events with >= 20 units
  * source dependence: eta^2_H across media domains with >= 5 units (domain of the representative record)
  * supervised components: predicted vs label class distribution, per-class recall, classes never predicted
  * reference rows S_v0/F_v0/D_v0 (the AI-assisted labels) so that event/source dependence of predictions can be
    compared with that of their targets (prediction eta^2 >> label eta^2 indicates event/topic shortcut learning)
  (first run without these additions: models/phase4_abs_v1/audit_20261123 — superseded by audit_20261123b)
  * C4 redundancy: Spearman correlations among C4 features (|rho| >= 0.7 flagged)
  * C4 urgency lexicon: headlines matching each term (terms are context-free, e.g. 'live', 'watch')
eta^2_H and rho describe association only; labels are AI-assisted (not human), so nothing here is validation.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kruskal, spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from abs_common import SEED, DATA_SHA256, load_records  # noqa: E402
from abs_components import URGENCY  # noqa: E402

RUN = Path("models/phase4_abs_v1/run_20261122b")
RS = Path("models/phase5_rs_v1/run_20261123/rs_features.csv")
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def eta2_h(values, groups, min_n):
    df = pd.DataFrame({"v": values, "g": groups}).dropna()
    keep = df.g.value_counts()
    keep = keep[keep >= min_n].index
    df = df[df.g.isin(keep)]
    gs = [g.v.to_numpy() for _, g in df.groupby("g")]
    if len(gs) < 2 or df.v.nunique() < 2:
        return np.nan, len(gs), len(df)
    H, _ = kruskal(*gs)
    n, k = len(df), len(gs)
    return max(0.0, (H - k + 1) / (n - k)), k, n


def rho_ci(x, y, clusters, n_boot=1000, seed=SEED):
    d = pd.DataFrame({"x": x, "y": y, "c": clusters}).dropna()
    if d.x.nunique() < 2 or d.y.nunique() < 2:
        return np.nan, np.nan, np.nan, len(d)
    r = spearmanr(d.x, d.y).statistic
    idx = {c: np.where(d.c.to_numpy() == c)[0] for c in d.c.unique()}
    keys = list(idx)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n_boot):
        sel = np.concatenate([idx[keys[j]] for j in rng.integers(0, len(keys), len(keys))])
        xs, ys = d.x.to_numpy()[sel], d.y.to_numpy()[sel]
        if np.unique(xs).size > 1 and np.unique(ys).size > 1:
            bs.append(spearmanr(xs, ys).statistic)
    lo, hi = np.percentile(bs, [2.5, 97.5]) if bs else (np.nan, np.nan)
    return r, lo, hi, len(d)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    recs = load_records()                                           # checks the frozen-dataset hash
    dom = recs.set_index("record_id")["domain"]
    title = recs.set_index("record_id")["title"]
    rs = pd.read_csv(RS)[["input_group_id", "n_words"]]
    fmt = pd.read_csv(RUN / "C4_presentation_formatting/formatting_features.csv").drop(columns=["S_label"])
    ali = pd.read_csv(RUN / "C3_alignment_proxy/alignment_scores.csv")[
        ["input_group_id", "cos_headline_lead", "cos_headline_body", "sbert_cos_headline_lead", "sbert_cos_headline_body"]]
    oof = {}
    for comp, folder in (("S", "C1_sensationalism"), ("F", "C2_framing_intensity"), ("D", "C3_distortion_classifier")):
        o = pd.read_csv(RUN / folder / "oof_predictions.csv", dtype={"representative_record_id": str})
        oof[comp] = o
    base = oof["S"][["input_group_id", "content_cluster_id", "event_id", "representative_record_id"]]
    for comp in ("F", "D"):
        base = base.merge(oof[comp][["input_group_id", "content_cluster_id", "event_id", "representative_record_id"]],
                          how="outer", on=["input_group_id", "content_cluster_id", "event_id", "representative_record_id"])
    base = base.drop_duplicates("input_group_id")
    for comp in ("S", "F", "D"):
        base = base.merge(oof[comp][["input_group_id", "oof_prediction", "label"]].rename(
            columns={"oof_prediction": f"{comp}_oof", "label": f"{comp}_v0"}), how="left", on="input_group_id")
    base = base.merge(ali, how="left", on="input_group_id").merge(fmt, how="left", on="input_group_id").merge(
        rs, how="left", on="input_group_id")
    base["domain"] = base.representative_record_id.map(dom)
    base["headline"] = base.representative_record_id.map(title)
    if base.domain.isna().any() or base.n_words.isna().any():
        sys.exit("STOP: unmatched domain or n_words")
    single = ~base.event_id.str.contains(";")
    feats = ["S_v0", "F_v0", "D_v0",                      # reference rows: the AI-assisted labels themselves
             "S_oof", "F_oof", "D_oof", "cos_headline_lead", "cos_headline_body", "sbert_cos_headline_lead",
             "sbert_cos_headline_body"] + [c for c in fmt.columns if c != "input_group_id"]
    rows = []
    for f in feats:
        v = base[f]
        vv = v.dropna()
        mode_share = float(vv.value_counts(normalize=True).iloc[0])
        r_b, lo_b, hi_b, n_b = rho_ci(v, base.n_words, base.content_cluster_id)
        if f == "headline_words":
            r_h = lo_h = hi_h = np.nan
        else:
            r_h, lo_h, hi_h, _ = rho_ci(v, base.headline_words, base.content_cluster_id)
        e_eta, e_k, e_n = eta2_h(v[single], base.event_id[single], 20)
        d_eta, d_k, d_n = eta2_h(v, base.domain, 5)
        rows.append({"feature": f, "n": len(vv), "distinct_values": int(vv.nunique()), "modal_value_share": mode_share,
                     "share_nonzero": float((vv != 0).mean()),
                     "rho_body_words": r_b, "rho_body_CI95_lo": lo_b, "rho_body_CI95_hi": hi_b,
                     "rho_headline_words": r_h, "rho_headline_CI95_lo": lo_h, "rho_headline_CI95_hi": hi_h,
                     "event_eta2_H": e_eta, "events_k": e_k, "event_units": e_n,
                     "domain_eta2_H": d_eta, "domains_k_ge5": d_k, "domain_units": d_n})
    diag = pd.DataFrame(rows)
    diag.to_csv(out / "feature_diagnostics.csv", index=False)
    # predicted vs label distribution
    pd_rows = []
    for comp in ("S", "F", "D"):
        lab = base[f"{comp}_v0"].dropna().astype(int).value_counts()
        pre = base[f"{comp}_oof"].dropna().astype(int).value_counts()
        n = int(base[f"{comp}_v0"].notna().sum())
        yy, pp = base[f"{comp}_v0"], base[f"{comp}_oof"]
        for c in range(5):
            sup = int((yy == c).sum())
            pd_rows.append({"component": comp, "class": c, "label_count": int(lab.get(c, 0)), "predicted_count": int(pre.get(c, 0)),
                            "recall_of_class": float(((yy == c) & (pp == c)).sum() / sup) if sup else np.nan,
                            "correct_predictions": int(((yy == c) & (pp == c)).sum()),
                            "label_share": lab.get(c, 0) / n, "predicted_share": pre.get(c, 0) / n,
                            "never_predicted_but_present": bool(lab.get(c, 0) > 0 and pre.get(c, 0) == 0)})
    pd.DataFrame(pd_rows).to_csv(out / "predicted_vs_label_distribution.csv", index=False)
    # C4 redundancy
    c4 = [c for c in fmt.columns if c != "input_group_id"]
    cm = base[c4].corr(method="spearman")
    red = [{"feature_a": a, "feature_b": b, "spearman_rho": float(cm.loc[a, b])}
           for i, a in enumerate(c4) for b in c4[i + 1:] if pd.notna(cm.loc[a, b]) and abs(cm.loc[a, b]) >= 0.7]
    cm.to_csv(out / "C4_feature_spearman_matrix.csv")
    pd.DataFrame(red, columns=["feature_a", "feature_b", "spearman_rho"]).to_csv(out / "C4_redundant_pairs_abs_rho_ge_0.7.csv", index=False)
    # urgency lexicon
    low = base.headline.str.lower()
    urg = [{"term": t, "headlines_matching": int(low.map(lambda s: bool(re.search(r"(?<![a-z])" + re.escape(t) + r"(?![a-z])", s))).sum()),
            "example_headlines": " || ".join(base.headline[low.map(lambda s: bool(re.search(r"(?<![a-z])" + re.escape(t) + r"(?![a-z])", s)))].head(3))}
           for t in URGENCY]
    pd.DataFrame(urg).to_csv(out / "C4_urgency_term_matches.csv", index=False)
    meta = {"script": Path(__file__).name, "script_sha256": sha(__file__), "dataset_sha256": DATA_SHA256,
            "phase4_run": str(RUN), "phase4_manifest_sha256": sha(RUN / "RUN_MANIFEST.json"), "rs_features_sha256": sha(RS),
            "units": len(base), "seed": SEED, "bootstrap": 1000,
            "note": "Descriptive audit diagnostics; AI-assisted labels; not validation"}
    (out / "RUN_METADATA.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    pd.set_option("display.width", 250)
    print(diag[["feature", "n", "distinct_values", "modal_value_share", "share_nonzero", "rho_body_words", "rho_body_CI95_lo",
                "rho_body_CI95_hi", "rho_headline_words", "event_eta2_H", "domain_eta2_H", "domains_k_ge5"]].round(3).to_string(index=False))
    print(pd.DataFrame(pd_rows).round(3).to_string(index=False))
    print("redundant C4 pairs:", red)
    print(pd.DataFrame(urg)[["term", "headlines_matching"]].to_string(index=False))


if __name__ == "__main__":
    main()
