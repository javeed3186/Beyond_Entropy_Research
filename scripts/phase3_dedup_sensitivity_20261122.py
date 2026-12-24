"""Phase 3 deduplication sensitivity analysis (A original / B one record per content cluster / C cluster means).

Run from the repository root:  python -I -B scripts/phase3_dedup_sensitivity_20261122.py OUT_DIR
OUT_DIR must not exist. Inputs are read only.

Method (unchanged from phase3_event_inferential_analysis.py, whose holm_adjust() is loaded and reused):
  * population: final_eligibility_decision in {eligible, eligible_with_quality_caveat}; scores final_S/F/D, no imputation
  * events: E001, E002, E005, E006, E008, E009 (fixed; the six events of the original analysis)
  * omnibus: scipy.stats.kruskal; epsilon^2 = max(0, (H - k + 1) / (n - k)); Holm across the 3 omnibus tests
  * pairwise: scipy.stats.mannwhitneyu(two-sided, asymptotic); rank-biserial = 2U/(n_a n_b) - 1;
    Holm across all 45 pairwise tests (3 constructs x 15 pairs) within each analysis
Content cluster (scripts/reconcile_phase4_labels.py, normalize() line 19, digest() line 23, lines 148-153):
  "C_" + sha256(normalize(article_text))[:16], normalize = lowercase + collapse whitespace; article_text = column `text`
  of data/processed/pilot_text_dataset_review_ready.csv matched by url (as in that script).
  Deduplication is done within each event (a cluster spanning events is kept in each event's analysis).
  B: one record per (event, cluster), chosen with numpy default_rng(20261122) over groups in sorted order, records
     sorted by numeric record_id.  C: per (event, cluster) mean of the available scores of that construct.
Scores are AI-assisted labels (not independent human annotation)."""
import hashlib, importlib.util, json, re, sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kruskal, mannwhitneyu

R = Path.cwd()
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=False)
DATA = R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
TEXTS = R / "data/processed/pilot_text_dataset_review_ready.csv"
ORIG = R / "phase3_event_inferential_analysis.py"
EVENTS = ["E001", "E002", "E005", "E006", "E008", "E009"]
SCORES = ["final_S", "final_F", "final_D"]
SEED = 20261122
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec = importlib.util.spec_from_file_location("p3inf", ORIG); P3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(P3)
spec2 = importlib.util.spec_from_file_location("rec", R / "scripts/reconcile_phase4_labels.py"); REC = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(REC)
cluster_id = lambda text: "C_" + REC.digest(REC.normalize(text))[:16]          # exactly lines 151-153

df = pd.read_csv(DATA, low_memory=False)
df = df[df["final_eligibility_decision"].isin(["eligible", "eligible_with_quality_caveat"])].copy()
for s in SCORES:
    df[s] = pd.to_numeric(df[s], errors="coerce")
tx = pd.read_csv(TEXTS, dtype=str).fillna("")
if tx["url"].duplicated().any():
    raise SystemExit("STOP: duplicate url in the text file; the url match of reconcile_phase4_labels.py would be ambiguous")
df = df.merge(tx[["url", "text"]].rename(columns={"text": "article_text"}), on="url", how="left", validate="one_to_one")
if df["article_text"].isna().any() or df["article_text"].str.strip().eq("").any():
    raise SystemExit("STOP: records without article text after the url match")
df["content_cluster_id"] = df["article_text"].map(cluster_id)
df["cluster_id_from_full_article_text"] = df["full_article_text"].fillna("").map(cluster_id)
diff_src = df[df["content_cluster_id"] != df["cluster_id_from_full_article_text"]][["record_id", "event_id"]]
df = df[df["event_id"].isin(EVENTS)].copy()


def run(frame, label):
    om, pw = [], []
    for s in SCORES:
        v = frame[["event_id", s]].dropna()
        groups = {e: v.loc[v.event_id == e, s].to_numpy() for e in EVENTS}
        H, p = kruskal(*groups.values())
        n, k = sum(len(g) for g in groups.values()), len(groups)
        om.append({"analysis": label, "construct": s, "n": n, **{f"n_{e}": len(groups[e]) for e in EVENTS},
                   "kruskal_H": H, "p_value": p, "epsilon_squared": max(0, (H - k + 1) / (n - k))})
        for a, b in combinations(EVENTS, 2):
            r = mannwhitneyu(groups[a], groups[b], alternative="two-sided", method="asymptotic")
            pw.append({"analysis": label, "construct": s, "event_a": a, "event_b": b, "n_a": len(groups[a]), "n_b": len(groups[b]),
                       "median_a": np.median(groups[a]), "median_b": np.median(groups[b]), "mann_whitney_U": r.statistic,
                       "raw_p_value": r.pvalue, "rank_biserial_effect": 2 * r.statistic / (len(groups[a]) * len(groups[b])) - 1})
    om, pw = pd.DataFrame(om), pd.DataFrame(pw)
    om["holm_adjusted_p"] = P3.holm_adjust(om["p_value"].values); om["adjusted_significant_0_05"] = om["holm_adjusted_p"] < 0.05
    pw["holm_adjusted_p"] = P3.holm_adjust(pw["raw_p_value"].values); pw["adjusted_significant_0_05"] = pw["holm_adjusted_p"] < 0.05
    return om, pw


# A: original
omA, pwA = run(df, "A_original_records")
# B: one record per (event, cluster)
rng = np.random.default_rng(SEED)
df["_rid"] = pd.to_numeric(df["record_id"])
pick = []
for (e, c), g in sorted(df.groupby(["event_id", "content_cluster_id"]), key=lambda kv: kv[0]):
    g = g.sort_values("_rid")
    pick.append(g.iloc[int(rng.integers(len(g)))])
dfB = pd.DataFrame(pick)
omB, pwB = run(dfB, "B_one_record_per_cluster_seed20261122")
# C: cluster means per (event, cluster)
dfC = df.groupby(["event_id", "content_cluster_id"])[SCORES].mean().reset_index()
omC, pwC = run(dfC, "C_cluster_means")
om = pd.concat([omA, omB, omC]); pw = pd.concat([pwA, pwB, pwC])
# validation of A against the existing Phase 3 tables
o_om = pd.read_csv(R / "Phase3_Analysis/tables/event_kruskal_wallis_tests.csv")
o_pw = pd.read_csv(R / "Phase3_Analysis/tables/event_pairwise_mann_whitney_tests.csv")
vA = {"omnibus_max_abs_diff_H": float(max(abs(omA.set_index("construct").kruskal_H - o_om.set_index("score").kruskal_H))),
      "omnibus_max_abs_diff_holm_p": float(max(abs(omA.set_index("construct").holm_adjusted_p - o_om.set_index("score").holm_adjusted_p))),
      "omnibus_n_equal": bool((omA.set_index("construct").n == o_om.set_index("score").total_n).all()),
      "pairwise_rows": int(len(pwA)), "pairwise_max_abs_diff_U": float(max(abs(pwA.mann_whitney_U.values - o_pw.mann_whitney_U.values))),
      "pairwise_max_abs_diff_holm_p": float(max(abs(pwA.holm_adjusted_p.values - o_pw.holm_adjusted_p.values))),
      "pairwise_same_order": bool((pwA[["construct", "event_a", "event_b"]].values == o_pw[["score", "event_a", "event_b"]].values).all())}
# clusters
cl = df.groupby("content_cluster_id").agg(n_records=("record_id", "size"), events=("event_id", lambda s: ";".join(sorted(set(s))))).reset_index()
cross = cl[cl.events.str.contains(";")]
per_event = pd.DataFrame([{"event_id": e, "records": int((df.event_id == e).sum()),
                           "content_clusters": int(df.loc[df.event_id == e, "content_cluster_id"].nunique())} for e in EVENTS])
# main table
main = []
for lab, o, p in [("A", omA, pwA), ("B", omB, pwB), ("C", omC, pwC)]:
    for _, r in o.iterrows():
        main.append({"construct": r.construct.replace("final_", ""), "analysis": lab, "n": int(r.n), "kruskal_H": round(r.kruskal_H, 4),
                     "epsilon_squared": round(r.epsilon_squared, 4), "holm_adjusted_omnibus_p": f"{r.holm_adjusted_p:.3e}",
                     "significant_pairwise_of_15": int(p[(p.construct == r.construct)].adjusted_significant_0_05.sum())})
main = pd.DataFrame(main).sort_values(["construct", "analysis"], key=lambda s: s.map({"S": 0, "F": 1, "D": 2}) if s.name == "construct" else s)
main.to_csv(OUT / "MAIN_TABLE_dedup_sensitivity.csv", index=False)
om.to_csv(OUT / "omnibus_all_analyses.csv", index=False)
pw.to_csv(OUT / "pairwise_all_analyses.csv", index=False)
per_event.to_csv(OUT / "event_records_and_clusters.csv", index=False)
cross.to_csv(OUT / "cross_event_clusters.csv", index=False)
dfB[["record_id", "event_id", "content_cluster_id"]].to_csv(OUT / "B_selected_records.csv", index=False)
diff_src.to_csv(OUT / "records_where_text_sources_give_different_cluster_ids.csv", index=False)
meta = {"inputs": {"dataset": sha(DATA), "texts": sha(TEXTS), "phase3_event_inferential_analysis.py": sha(ORIG),
                   "reconcile_phase4_labels.py": sha(R / "scripts/reconcile_phase4_labels.py")},
        "events": EVENTS, "seed_B": SEED, "validation_A_vs_existing_phase3_tables": vA,
        "eligible_records_in_six_events": int(len(df)), "content_clusters_in_six_events": int(df.content_cluster_id.nunique()),
        "cross_event_clusters": int(len(cross)), "B_records": int(len(dfB)), "C_units": int(len(dfC)),
        "records_with_different_cluster_id_if_full_article_text_were_used": diff_src.to_dict("records"),
        "note": "AI-assisted S/F/D labels; exploratory tests, not causal evidence"}
json.dump(meta, open(OUT / "RUN_METADATA.json", "w"), indent=1, default=str)
print(main.to_string(index=False)); print(json.dumps(meta, indent=1, default=str))
