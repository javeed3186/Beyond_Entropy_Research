"""Beyond Entropy — comprehensive project report: tables and figures (2026-11-24).

Read-only with respect to every input: V1 frozen outputs (Phase 2/3/4/5/6 result files), V2 feasibility outputs
(T1/T2/T3), and a *snapshot* of the live V2 Phase 1 tables (copied first; the running collector is never touched).
Writes only into reports/project_report_20261124/{tables,figures} and ASSET_MANIFEST.json.

Run (repository root):  .venv/Scripts/python.exe -I -B scripts/report_20261124/build_report_assets.py
New analyses executed here (exploratory, on existing V1 features; no new labels):
  RS-1 dimension mapping + within-dimension consistency; RS-2 event comparisons (Kruskal-Wallis, eta2_H, Holm),
  record-level groups vs one-per-content-cluster; RS-3 outlet comparisons; RS-4 length association.
"""
import csv
import hashlib
import json
import math
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "project_report_20261124"
TAB, FIG = OUT / "tables", OUT / "figures"
for d in (TAB, FIG):
    d.mkdir(parents=True, exist_ok=True)
SEED = 20261124
rng = np.random.default_rng(SEED)
MD = {}          # table name -> markdown
FACTS = {}       # named numbers used in the narrative
FIGS = []        # (file, title)
INPUTS = set()
plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "figure.dpi": 150, "savefig.bbox": "tight",
                     "axes.spines.top": False, "axes.spines.right": False})
C_BLUE, C_ORANGE, C_GREY, C_GREEN, C_RED = "#2b6cb0", "#dd6b20", "#8a8f98", "#2f855a", "#c53030"


def p(rel):
    INPUTS.add(rel)
    return REPO / rel


def save_table(name, df, md_cols=None, floatfmt=3):
    df.to_csv(TAB / f"{name}.csv", index=False)
    d = df[md_cols] if md_cols else df

    def fmt(v):
        if isinstance(v, float):
            if math.isnan(v):
                return "—"
            if abs(v) < 0.001 and v != 0:
                return f"{v:.1e}"
            return f"{v:.{floatfmt}f}"
        return str(v)
    lines = ["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * len(d.columns)]
    for _, r in d.iterrows():
        lines.append("| " + " | ".join(fmt(v) for v in r.values) + " |")
    MD[name] = "\n".join(lines)


def save_fig(fig, name, title):
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)
    FIGS.append((f"{name}.png", title))


def eta2_h(H, k, n):
    return (H - k + 1) / (n - k)


def holm(pvals):
    p_ = np.asarray(pvals, float)
    order = np.argsort(p_)
    adj = np.empty_like(p_)
    m = len(p_)
    running = 0.0
    for i, idx in enumerate(order):
        running = max(running, (m - i) * p_[idx])
        adj[idx] = min(1.0, running)
    return adj


# =================================================================================================== V1 corpus
v1 = pd.read_csv(p("Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"), encoding="utf-8-sig")
FACTS["v1_dataset_sha256"] = hashlib.sha256(p("Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv")
                                            .read_bytes()).hexdigest()
FACTS["v1_records"] = len(v1)
FACTS["v1_domains"] = int(v1["domain"].nunique())
ev_names = {r["event_id"]: r["event_name"] for r in csv.DictReader(open(p("event_list.csv"), encoding="utf-8-sig"))}
erc = pd.read_csv(p("reports/final_evidence/task3_phase3_dedup_sensitivity/event_records_and_clusters.csv"))
v1_ev = v1.groupby("event_id").agg(records=("record_id", "size"), domains=("domain", "nunique")).reset_index()
v1_ev = v1_ev.merge(erc.rename(columns={"records": "eligible_records"}), on="event_id", how="left")
v1_ev["event"] = v1_ev["event_id"].map(ev_names)
save_table("T01_v1_records_by_event", v1_ev[["event_id", "event", "records", "eligible_records", "content_clusters",
                                             "domains"]])

# domains concentration V1
dom = v1["domain"].value_counts()
FACTS["v1_top10_domain_share"] = round(dom.head(10).sum() / len(v1), 3)
save_table("T02_v1_top_domains", dom.head(15).rename_axis("domain").reset_index(name="records"))

# Figure: records vs content clusters per event (syndication)
fig, ax = plt.subplots(figsize=(6.4, 3.0))
x = np.arange(len(v1_ev))
ax.bar(x - 0.2, v1_ev["eligible_records"].fillna(0), 0.4, label="Eligible records", color=C_BLUE)
ax.bar(x + 0.2, v1_ev["content_clusters"].fillna(0), 0.4, label="Content clusters (unique bodies)", color=C_ORANGE)
ax.set_xticks(x, v1_ev["event_id"])
ax.set_ylabel("Count (articles)")
ax.set_xlabel("Event")
ax.legend(frameon=False)
ax.set_title("V1: eligible records vs unique content clusters per event (n = 733 records)")
save_fig(fig, "fig03_v1_syndication_by_event", "V1 records vs content clusters per event")

# =================================================================================================== V1 human agreement
pil = pd.read_csv(p("reports/Phase2/PHASE2_SUBMISSION_CLOSURE_20261124/A1_A2_AGREEMENT_SUMMARY.csv"))
pil = pil[pil["pair"].str.contains("pilot", case=False)]
lo_col = [c for c in pil.columns if c.startswith("ci95_lo")][0]
hi_col = [c for c in pil.columns if c.startswith("ci95_hi")][0]
cal = pd.read_csv(p("phase2_v1/09_calibration_round1/analysis_PROVISIONAL_20261124_A4_3dbb6e20/analysis_all_units/"
                    "alpha_by_construct.csv"))
agr = []
for _, r in pil.iterrows():
    agr.append({"exercise": "Pilot (draft-0.4, 40 items)", "construct": r["construct"], "metric": "ordinal",
                "alpha": float(r["kalpha_ordinal_independent_impl"]), "ci95_lo": float(r[lo_col]),
                "ci95_hi": float(r[hi_col])})
for _, r in cal.iterrows():
    agr.append({"exercise": "Calibration round 1 (draft-0.5, 40 units)", "construct": r["construct"],
                "metric": r["metric"], "alpha": float(r["alpha"]), "ci95_lo": float(r["ci95_lo"]),
                "ci95_hi": float(r["ci95_hi"])})
agr = pd.DataFrame(agr)
save_table("T05_v1_human_agreement", agr)
fig, ax = plt.subplots(figsize=(6.4, 3.4))
yl = []
for i, r in agr.iloc[::-1].reset_index(drop=True).iterrows():
    col = C_GREY if "Pilot" in r["exercise"] else C_BLUE
    ax.errorbar(r["alpha"], i, xerr=[[r["alpha"] - r["ci95_lo"]], [r["ci95_hi"] - r["alpha"]]], fmt="o", color=col,
                capsize=2)
    yl.append(("Pilot: " if "Pilot" in r["exercise"] else "Cal. 1: ") + r["construct"])
ax.set_yticks(range(len(yl)), yl)
for v, ls in ((0.667, ":"), (0.8, "--")):
    ax.axvline(v, color=C_RED, ls=ls, lw=1)
ax.axvline(0, color="black", lw=0.5)
ax.set_xlabel("Krippendorff's α (95 % bootstrap CI)")
ax.set_title("Human agreement: pilot (grey) vs calibration round 1 (blue); red = 0.667 / 0.800")
save_fig(fig, "fig04_v1_human_agreement_forest", "Human agreement, pilot vs calibration round 1")

# =================================================================================================== V1 event effects
dd = pd.read_csv(p("reports/final_evidence/task3_phase3_dedup_sensitivity/MAIN_TABLE_dedup_sensitivity.csv"))
lab = {"A": "All records", "B": "One record per cluster", "C": "Cluster means"}
dd["analysis_label"] = dd["analysis"].map(lab)
save_table("T06_v1_event_effects_dedup", dd[["construct", "analysis_label", "n", "kruskal_H", "epsilon_squared",
                                             "holm_adjusted_omnibus_p", "significant_pairwise_of_15"]])
fig, ax = plt.subplots(figsize=(5.2, 2.8))
cons = ["S", "F", "D"]
for j, (a, col) in enumerate((("A", C_BLUE), ("B", C_ORANGE), ("C", C_GREEN))):
    vals = [float(dd[(dd.construct == c) & (dd.analysis == a)]["epsilon_squared"].iloc[0]) for c in cons]
    ax.bar(np.arange(3) + (j - 1) * 0.27, vals, 0.27, label=lab[a], color=col)
ax.set_xticks(range(3), ["Sensationalism (S)", "Framing (F)", "Misalignment (D)"])
ax.set_ylabel("Event effect size η²_H")
ax.legend(frameon=False, fontsize=8)
ax.set_title("V1: event differences before and after syndication control (6 events)")
save_fig(fig, "fig05_v1_event_effects_dedup", "Event effect sizes with and without syndicated duplicates")

# =================================================================================================== V1 ABS
M = "models/phase4_abs_v1/run_20261122b"
rows = []
for comp, folder in (("C1 Sensationalism (S)", "C1_sensationalism"), ("C2 Framing intensity (F)", "C2_framing_intensity"),
                     ("C3b Misalignment (D)", "C3_distortion_classifier")):
    m = json.load(open(p(f"{M}/{folder}/metrics.json")))
    rows.append({"component": comp, "n_units": m["model"]["n"], "accuracy": m["model"]["accuracy"],
                 "baseline_accuracy": m["majority_baseline"]["accuracy"],
                 "macro_f1": m["model"]["macro_f1_present_classes"], "macro_f1_lo": m["model_ci"]["macro_f1_ci95"][0],
                 "macro_f1_hi": m["model_ci"]["macro_f1_ci95"][1], "baseline_macro_f1":
                     m["majority_baseline"]["macro_f1_present_classes"],
                 "qwk": m["model"]["quadratic_weighted_kappa"], "qwk_lo": m["model_ci"]["qwk_ci95"][0],
                 "qwk_hi": m["model_ci"]["qwk_ci95"][1], "within_one_accuracy": m["model"]["within_one_accuracy"]})
    lo = pd.read_csv(p(f"{M}/{folder}/leave_one_event_out.csv"))
    lo["component"] = comp
    rows[-1]["loeo_mean_macro_f1"] = lo["macro_f1_present_classes"].mean()
    rows[-1]["_loeo"] = lo
abs_cv = pd.DataFrame([{k: v for k, v in r.items() if k != "_loeo"} for r in rows])
save_table("T07_v1_abs_cross_validated", abs_cv)
loeo = pd.concat([r["_loeo"] for r in rows])
save_table("T08_v1_abs_leave_one_event_out", loeo[["component", "held_out_event", "n", "accuracy",
                                                  "majority_baseline_accuracy", "macro_f1_present_classes", "qwk"]])
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))
ax = axes[0]
for i, r in abs_cv.iterrows():
    ax.errorbar(i, r["macro_f1"], yerr=[[r["macro_f1"] - r["macro_f1_lo"]], [r["macro_f1_hi"] - r["macro_f1"]]],
                fmt="o", color=C_BLUE, capsize=3, label="Model (95 % CI)" if i == 0 else None)
    ax.plot(i, r["baseline_macro_f1"], "s", color=C_GREY, label="Majority baseline" if i == 0 else None)
    ax.plot(i, r["loeo_mean_macro_f1"], "^", color=C_ORANGE, label="Leave-one-event-out mean" if i == 0 else None)
ax.set_xticks(range(len(abs_cv)), ["C1 S", "C2 F", "C3b D"])
ax.set_ylabel("Macro-F1 (present classes)")
ax.set_ylim(0, 0.6)
ax.legend(frameon=False, fontsize=7)
ax.set_title("Cross-validated vs held-out-event performance")
ax = axes[1]
piv = loeo.pivot(index="held_out_event", columns="component", values="macro_f1_present_classes")
piv.plot(kind="bar", ax=ax, color=[C_BLUE, C_ORANGE, C_GREEN], width=0.8)
ax.set_xlabel("Held-out event")
ax.set_ylabel("Macro-F1")
ax.legend(frameon=False, fontsize=6)
ax.set_title("Leave-one-event-out macro-F1")
save_fig(fig, "fig06_v1_abs_performance", "ABS component performance: CV vs leave-one-event-out")

pv = pd.read_csv(p("models/phase4_abs_v1/audit_20261123b/predicted_vs_label_distribution.csv"))
save_table("T09_v1_abs_predicted_vs_label", pv[["component", "class", "label_count", "predicted_count",
                                               "recall_of_class"]])
fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.4), sharey=False)
for ax, comp in zip(axes, ["S", "F", "D"]):
    sub = pv[pv.component == comp]
    xx = np.arange(len(sub))
    ax.bar(xx - 0.2, sub["label_count"], 0.4, color=C_GREY, label="AI-assisted label")
    ax.bar(xx + 0.2, sub["predicted_count"], 0.4, color=C_BLUE, label="Out-of-fold prediction")
    ax.set_xticks(xx, sub["class"].astype(str))
    ax.set_title(comp)
    ax.set_xlabel("Category")
axes[0].set_ylabel("Units")
axes[0].legend(frameon=False, fontsize=7)
fig.suptitle("ABS: predicted vs label distributions (input groups; S n=544, F n=542, D n=545)", fontsize=9)
save_fig(fig, "fig07_v1_abs_predicted_vs_label", "Predicted vs label category distributions")

abl = pd.read_csv(p("models/phase6_v1/run_20261123c/6_2_input_ablation.csv"))
save_table("T10_v1_abs_input_ablation", abl[["component", "variant", "n", "macro_f1", "qwk", "diff_macro_f1_vs_ref",
                                            "diff_macro_f1_ci95"]])
ab = abl[abl["variant"] != "headline+body"].copy()
ab[["lo", "hi"]] = ab["diff_macro_f1_ci95"].apply(lambda s: pd.Series(json.loads(s)))
fig, ax = plt.subplots(figsize=(5.4, 2.6))
labels = []
for i, (_, r) in enumerate(ab.iterrows()):
    ax.errorbar(r["diff_macro_f1_vs_ref"], i, xerr=[[r["diff_macro_f1_vs_ref"] - r["lo"]], [r["hi"] - r["diff_macro_f1_vs_ref"]]],
                fmt="o", color=C_ORANGE if "headline_only" in r["variant"] else C_BLUE, capsize=2)
    labels.append(f"{r['component']}: {r['variant'].replace('_', ' ')}")
ax.set_yticks(range(len(labels)), labels)
ax.axvline(0, color="black", lw=0.6)
ax.set_xlabel("Δ macro-F1 vs headline+body (95 % cluster-bootstrap CI)")
ax.set_title("ABS input ablation: removing the body costs more than removing the headline")
save_fig(fig, "fig08_v1_abs_ablation", "ABS input ablation")

ext = json.load(open(p("models/phase4_abs_v1/external_clickbait17_20261124/EXTERNAL_CLICKBAIT17_RESULTS.json")))["results"]
ext_t = pd.DataFrame([{"test": k, "n_posts": v["n_posts"], "spearman_rho": v["spearman_rho"], "ci95_lo": v["ci95_lo"],
                       "ci95_hi": v["ci95_hi"]} for k, v in ext.items() if k.startswith("E")])
save_table("T11_v1_abs_external_clickbait17", ext_t)
FACTS["clickbait_crowd_alpha"] = round(ext["context_human_alpha_ordinal_5_judgments"]["alpha"], 3)

# =================================================================================================== V1 RS (new analyses)
rs = pd.read_csv(p("models/phase5_rs_v1/run_20261123/rs_features.csv"))
rec2dom = dict(zip(v1["record_id"], v1["domain"]))
rs["domain"] = rs["representative_record_id"].map(rec2dom)
DIMS = {"R1 Attribution": ["attribution_verbs_per_1k_words", "according_to_per_1k_words", "quoted_spans_per_1k_words",
                           "attributed_sentence_share", "named_attribution_sentence_share"],
        "R2 Evidential support (proxy)": ["numeric_sentence_share"],
        "R3 Epistemic qualification": ["hedged_sentence_share"],
        "R4 Explanatory structure": ["causal_connectives_per_1k_words", "contrastive_connectives_per_1k_words",
                                     "inferential_connectives_per_1k_words"]}
FEATS = [f for v in DIMS.values() for f in v]
dist = pd.read_csv(p("models/phase5_rs_v1/run_20261123/rs_feature_distributions.csv"))
dist["dimension"] = dist["feature"].map({f: d for d, fs in DIMS.items() for f in fs}).fillna("Structure (control)")
save_table("T12_v1_rs_feature_distributions", dist[["dimension", "feature", "count", "mean", "50%", "75%", "max",
                                                   "zero_share"]])
fig, axes = plt.subplots(2, 5, figsize=(8.0, 3.6))
for ax, f in zip(axes.flat, FEATS):
    ax.hist(rs[f], bins=30, color=C_BLUE)
    ax.set_title(f.replace("_per_1k_words", " /1k").replace("_", " "), fontsize=7)
    ax.tick_params(labelsize=6)
fig.suptitle("RS feature distributions (V1 input groups, n = 548)", fontsize=9)
fig.supylabel("Input groups", fontsize=8)
save_fig(fig, "fig09_v1_rs_feature_distributions", "RS feature distributions")

corr = rs[FEATS + ["n_words"]].corr(method="spearman")
corr.to_csv(TAB / "T13_v1_rs_spearman_matrix.csv")
fig, ax = plt.subplots(figsize=(5.6, 4.6))
im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
short = [c.replace("_per_1k_words", "").replace("_sentence_share", " share").replace("_", " ") for c in corr.columns]
ax.set_xticks(range(len(short)), short, rotation=70, fontsize=6)
ax.set_yticks(range(len(short)), short, fontsize=6)
for i in range(len(short)):
    for j in range(len(short)):
        ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center", fontsize=5)
fig.colorbar(im, ax=ax, shrink=0.7, label="Spearman ρ")
ax.set_title("RS features: Spearman correlations (n = 548 input groups)")
save_fig(fig, "fig10_v1_rs_correlation_heatmap", "RS feature correlation matrix")

# RS-1 within-dimension consistency (composite justification check)
cons_rows = []
for dname, fs in DIMS.items():
    if len(fs) < 2:
        cons_rows.append({"dimension": dname, "n_features": len(fs), "mean_inter_feature_rho": float("nan"),
                          "cronbach_alpha_rank_z": float("nan"), "composite_supported": "single indicator"})
        continue
    z = rs[fs].rank().apply(lambda c: (c - c.mean()) / c.std())
    k = len(fs)
    alpha = k / (k - 1) * (1 - z.var().sum() / z.sum(axis=1).var())
    sub = rs[fs].corr(method="spearman").values
    mr = sub[np.triu_indices(k, 1)].mean()
    cons_rows.append({"dimension": dname, "n_features": k, "mean_inter_feature_rho": mr, "cronbach_alpha_rank_z": alpha,
                      "composite_supported": "yes (α ≥ 0.70)" if alpha >= 0.7 else "no (α < 0.70)"})
cons = pd.DataFrame(cons_rows)
save_table("T14_v1_rs_dimension_consistency", cons)
# all-RS composite
zall = rs[FEATS].rank().apply(lambda c: (c - c.mean()) / c.std())
k = len(FEATS)
FACTS["rs_all_feature_alpha"] = round(k / (k - 1) * (1 - zall.var().sum() / zall.sum(axis=1).var()), 3)

# RS-2 event comparisons: input groups vs one per content cluster; 6 events with >= 20 groups
big = [e for e, n in rs["event_id"].value_counts().items() if n >= 20]
FACTS["rs_events_compared"] = sorted(big)


def event_tests(df, label):
    out = []
    for f in FEATS:
        groups = [g[f].values for _, g in df[df.event_id.isin(big)].groupby("event_id")]
        H, pv_ = stats.kruskal(*groups)
        n = sum(len(g) for g in groups)
        out.append({"feature": f, "units": label, "n": n, "k_events": len(groups), "H": H, "p": pv_,
                    "eta2_H": eta2_h(H, len(groups), n)})
    o = pd.DataFrame(out)
    o["p_holm_11"] = holm(o["p"])
    return o


one_per_cluster = rs.sample(frac=1, random_state=SEED).drop_duplicates(["event_id", "content_cluster_id"])
ev_t = pd.concat([event_tests(rs, "input groups"), event_tests(one_per_cluster, "one per content cluster")])
ev_t["dimension"] = ev_t["feature"].map({f: d for d, fs in DIMS.items() for f in fs})
save_table("T15_v1_rs_event_tests", ev_t[["dimension", "feature", "units", "n", "H", "eta2_H", "p", "p_holm_11"]])
fig, ax = plt.subplots(figsize=(6.6, 3.2))
w = ev_t.pivot(index="feature", columns="units", values="eta2_H").reindex(FEATS)
yy = np.arange(len(w))
ax.barh(yy + 0.2, w["input groups"], 0.4, color=C_BLUE, label="Input groups")
ax.barh(yy - 0.2, w["one per content cluster"], 0.4, color=C_ORANGE, label="One per content cluster")
ax.set_yticks(yy, [f.replace("_per_1k_words", " /1k").replace("_", " ") for f in w.index], fontsize=7)
ax.set_xlabel("Event effect size η²_H (Kruskal–Wallis, 6 events)")
ax.legend(frameon=False, fontsize=7)
ax.set_title("RS features: event differences, with and without syndicated duplicates")
save_fig(fig, "fig11_v1_rs_event_effects", "RS event effect sizes")

# RS-3 outlets with >= 5 input groups
oc = rs["domain"].value_counts()
outl = oc[oc >= 5].index
o_rows = []
for f in FEATS:
    groups = [g[f].values for _, g in rs[rs.domain.isin(outl)].groupby("domain")]
    H, pv_ = stats.kruskal(*groups)
    n = sum(len(g) for g in groups)
    o_rows.append({"feature": f, "n": n, "k_outlets": len(groups), "H": H, "eta2_H": eta2_h(H, len(groups), n), "p": pv_})
o_t = pd.DataFrame(o_rows)
o_t["p_holm_11"] = holm(o_t["p"])
save_table("T16_v1_rs_outlet_tests", o_t)
FACTS["rs_outlets_compared"] = int(len(outl))

# RS-4 length association
ln = np.log(rs["n_words"])
len_rows = []
for f in FEATS:
    r_, pv_ = stats.spearmanr(rs[f], ln)
    len_rows.append({"feature": f, "spearman_rho_vs_log_words": r_, "p": pv_})
len_t = pd.DataFrame(len_rows)
len_t["p_holm_11"] = holm(len_t["p"])
save_table("T17_v1_rs_length_association", len_t)

# =================================================================================================== V1 Phase 6 exploratory
asc = pd.read_csv(p("models/phase6_v1/run_20261123c/6_1_and_6_4_associations.csv"))
main = asc[asc["analysis"].str.startswith("6.1 main")]
FACTS["abs_rs_n_assoc"] = int(len(main))
FACTS["abs_rs_max_abs_rho"] = round(float(main["spearman_rho"].abs().max()), 3)
FACTS["abs_rs_n_holm_sig"] = int((main["p_holm_66"] < 0.05).sum())
hm = main.pivot(index="rs_feature", columns="abs_indicator", values="spearman_rho")
hm.to_csv(TAB / "T18_v1_abs_rs_spearman.csv")
fig, ax = plt.subplots(figsize=(5.4, 4.0))
im = ax.imshow(hm.values, cmap="RdBu_r", vmin=-0.4, vmax=0.4, aspect="auto")
ax.set_xticks(range(hm.shape[1]), hm.columns, rotation=45, fontsize=7)
ax.set_yticks(range(hm.shape[0]), [i.replace("_per_1k_words", " /1k").replace("_", " ") for i in hm.index], fontsize=7)
for i in range(hm.shape[0]):
    for j in range(hm.shape[1]):
        ax.text(j, i, f"{hm.values[i, j]:.2f}", ha="center", va="center", fontsize=6)
fig.colorbar(im, ax=ax, label="Spearman ρ")
ax.set_title(f"ABS outputs × RS features (n = 544 input groups; {FACTS['abs_rs_n_assoc']} pairs)")
save_fig(fig, "fig12_v1_abs_rs_associations", "ABS × RS associations")
stab = pd.read_csv(p("models/phase6_v1/run_20261123c/6_1_stability_classification.csv"))
save_table("T19_v1_abs_rs_stability", stab.head(25))

# =================================================================================================== V2 acquisition evidence
t1 = pd.read_csv(p("reports/v2_execution/gdelt_completeness_summary_20261124/T1_A_matched_volume_vs_v1.csv"))
rec = {json.loads(l)["query_id"]: json.loads(l) for l in
       open(p("reports/v2_execution/gdelt_rate_limit_recovery_20261124/RECOVERY_LOG.jsonl"), encoding="utf-8")}
if "A_E010_v1query_timelinevolraw" in rec and rec["A_E010_v1query_timelinevolraw"]["outcome"] == "RECOVERED":
    t1.loc[t1.event_id == "E010", "gdelt_matched_all_languages"] = rec["A_E010_v1query_timelinevolraw"]["timeline_total"]
choices = json.load(open(p("reports/v2_execution/phase1_collection_20261124/QUERY_CHOICES.json"), encoding="utf-8"))
t1["mediacloud_matches_chosen_query"] = t1["event_id"].map(lambda e: choices[e]["count"]["relevant"])
t1["mediacloud_query_variant"] = t1["event_id"].map(lambda e: choices[e]["variant"])
save_table("T20_v2_source_volume_comparison", t1[["event_id", "v1_raw_retrieved", "v1_hit_cap", "gdelt_matched_all_languages",
                                                  "gdelt_matched_english", "mediacloud_query_variant",
                                                  "mediacloud_matches_chosen_query"]], floatfmt=0)
fig, ax = plt.subplots(figsize=(6.6, 3.0))
x = np.arange(len(t1))
ax.bar(x - 0.27, t1["v1_raw_retrieved"].fillna(0), 0.27, color=C_GREY, label="V1 retrieved (GDELT, capped)")
ax.bar(x, t1["gdelt_matched_english"].fillna(0), 0.27, color=C_ORANGE, label="GDELT matched, English (T1; blank = rate-limited)")
ax.bar(x + 0.27, t1["mediacloud_matches_chosen_query"], 0.27, color=C_BLUE, label="Media Cloud matches, chosen V2 query")
ax.set_yscale("log")
ax.set_xticks(x, t1["event_id"])
ax.set_ylabel("Articles (log scale)")
ax.set_xlabel("Event")
ax.legend(frameon=False, fontsize=7)
ax.set_title("Discovery volume per event: V1 retrieval vs GDELT matches vs Media Cloud")
save_fig(fig, "fig13_v2_source_volume", "Discovery volume by source")

qp = pd.read_csv(p("reports/v2_execution/phase1_collection_20261124/QUERY_PLAN_RELEVANCE_PROVISIONAL.csv"))
qs = qp.groupby(["event_id", "variant"])["relevance_provisional"].value_counts().unstack(fill_value=0).reset_index()
for c in ("ON_EVENT", "PERIPHERAL", "OFF_EVENT"):
    if c not in qs:
        qs[c] = 0
qs["n"] = qs[["ON_EVENT", "PERIPHERAL", "OFF_EVENT"]].sum(axis=1)
qs["on_event_share"] = qs["ON_EVENT"] / qs["n"]
qs["chosen"] = qs.apply(lambda r: "yes" if choices[r["event_id"]]["variant"] == r["variant"] else "", axis=1)
save_table("T21_v2_query_precision_samples", qs[["event_id", "variant", "n", "ON_EVENT", "PERIPHERAL", "OFF_EVENT",
                                                 "on_event_share", "chosen"]], floatfmt=2)

t2 = pd.read_csv(p("reports/v2_execution/mediacloud_feasibility_20261124/EXTRACTION_SAMPLE_RESULTS.csv"))
t3 = pd.read_csv(p("reports/v2_execution/acquisition_validation_t3_20261124/ARCHIVE_RECOVERY_RESULTS.csv"))
pub = t2["outcome"].value_counts()
arc = t3["outcome"].value_counts()
funnel = pd.DataFrame([
    {"stage": "Sampled URLs (T2)", "n": len(t2)},
    {"stage": "Publisher HTTP 200", "n": int((t2["http_status"] == 200).sum())},
    {"stage": "Publisher full text (>= 150 words)", "n": int(pub.get("EXTRACTED", 0))},
    {"stage": "Publisher retrieval failed (403/406/429/robots)", "n": int(pub.drop(["EXTRACTED", "SHORT_OR_PARTIAL",
                                                                                   "SHORT_OR_PARTIAL_PAYWALL_MARKER"],
                                                                                  errors="ignore").sum())},
    {"stage": "Archive copy exists (of 8 text failures)", "n": int(t3["archived_copy_exists"].sum())},
    {"stage": "Archive fetch permitted and recovered", "n": int(arc.get("RECOVERED", 0) + arc.get("RECOVERED_SHORT", 0))},
    {"stage": "Restricted (paywall/robots), not fetched", "n": int(arc.get("RESTRICTED_NOT_FETCHED", 0))},
    {"stage": "Full text available after fallback", "n": int(pub.get("EXTRACTED", 0) + arc.get("RECOVERED", 0) +
                                                             arc.get("RECOVERED_SHORT", 0))}])
save_table("T22_v2_retrieval_funnel_sample", funnel)
fig, ax = plt.subplots(figsize=(6.0, 2.8))
ax.barh(range(len(funnel))[::-1], funnel["n"], color=[C_GREY, C_BLUE, C_BLUE, C_RED, C_ORANGE, C_GREEN, C_RED, C_GREEN])
ax.set_yticks(range(len(funnel))[::-1], funnel["stage"], fontsize=7)
for i, v in zip(range(len(funnel))[::-1], funnel["n"]):
    ax.text(v + 0.2, i, str(v), va="center", fontsize=7)
ax.set_xlabel("URLs (feasibility sample, n = 20)")
ax.set_title("V2 text acquisition: publisher retrieval and archive fallback (T2/T3 sample)")
save_fig(fig, "fig14_v2_retrieval_funnel", "Text acquisition funnel (feasibility sample)")

# =================================================================================================== V2 interim discovery snapshot
snap_dir = OUT / "v2_snapshot"
snap_dir.mkdir(exist_ok=True)
live = REPO / "data" / "processed" / "v2_phase1_collection_20261124" / "tables"
snap = {}
for t in ("discovery_requests", "discovery_hits", "events", "query_specs"):
    src = live / f"{t}.csv"
    rows_ = []
    with open(src, newline="", encoding="utf-8") as fh:
        rd = csv.reader(fh)
        header = next(rd)
        for r in rd:
            if len(r) == len(header):  # a partially written last line (live append) is skipped
                rows_.append(r)
    snap[t] = pd.DataFrame(rows_, columns=header)
FACTS["v2_snapshot_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
hits = snap["discovery_hits"].copy()
hits["event_id"] = hits["hit_id"].str.split("-").str[1]
complete = sorted(p_.parent.name for p_ in (REPO / "data/raw/v2_phase1_collection_20261124/discovery").glob("*/_COMPLETE.json"))
FACTS["v2_events_complete"] = complete
FACTS["v2_hits"] = len(hits)
FACTS["v2_unique_articles"] = int(hits["article_id"].nunique())
FACTS["v2_unique_outlets"] = int(hits["domain_discovered"].nunique())
FACTS["v2_pages"] = len(snap["discovery_requests"])
cross = hits.groupby("article_id")["event_id"].nunique()
FACTS["v2_cross_event_articles"] = int((cross > 1).sum())
hits["title_norm"] = hits["title_discovered"].fillna("").str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
ev_rows = []
for e, g in hits.groupby("event_id"):
    vc = g["domain_discovered"].value_counts()
    n = len(g)
    tg = g["title_norm"].value_counts()
    ev_rows.append({"event_id": e, "status": "complete" if e in complete else "in progress",
                    "mc_matches": choices[e]["count"]["relevant"], "hits": n,
                    "unique_articles": g["article_id"].nunique(),
                    "duplicate_url_hits": n - g["article_id"].nunique(), "outlets": len(vc),
                    "top5_outlet_share": vc.head(5).sum() / n, "hhi": float(((vc / n) ** 2).sum()),
                    "english_share": float((g["lang_discovered"] == "en").mean()),
                    "stories_in_repeated_title_groups": int(tg[tg > 1].sum()),
                    "repeated_title_share": float(tg[tg > 1].sum() / n)})
v2e = pd.DataFrame(ev_rows)
save_table("T23_v2_interim_discovery_by_event", v2e, floatfmt=3)
lang = hits["lang_discovered"].fillna("unknown").value_counts()
save_table("T24_v2_interim_languages", lang.head(12).rename_axis("language").reset_index(name="stories"))
topd = hits["domain_discovered"].value_counts().head(15)
save_table("T25_v2_interim_top_outlets", topd.rename_axis("outlet").reset_index(name="stories"))
FACTS["v2_top15_share"] = round(topd.sum() / len(hits), 3)
FACTS["v2_english_share"] = round(float((hits["lang_discovered"] == "en").mean()), 3)

fig, axes = plt.subplots(1, 2, figsize=(7.6, 2.9))
ax = axes[0]
ax.bar(v2e["event_id"], v2e["unique_articles"], color=[C_BLUE if s == "complete" else C_GREY for s in v2e["status"]])
for i, r in v2e.iterrows():
    ax.text(i, r["unique_articles"], str(int(r["unique_articles"])), ha="center", va="bottom", fontsize=6)
ax.set_ylabel("Unique canonical articles")
ax.set_xlabel("Event (grey = discovery in progress)")
ax.set_title(f"V2 interim discovery (snapshot {FACTS['v2_snapshot_utc'][:16]}Z)")
ax.tick_params(axis="x", labelsize=7)
ax = axes[1]
ax.scatter(v2e["outlets"], v2e["top5_outlet_share"], color=C_BLUE)
for _, r in v2e.iterrows():
    ax.annotate(r["event_id"], (r["outlets"], r["top5_outlet_share"]), fontsize=6, xytext=(2, 2), textcoords="offset points")
ax.set_xlabel("Distinct outlets")
ax.set_ylabel("Top-5 outlet share")
ax.set_title("Outlet diversity vs concentration")
save_fig(fig, "fig15_v2_interim_discovery", "V2 interim discovery and outlet diversity")

fig, ax = plt.subplots(figsize=(5.4, 2.6))
ax.bar(range(len(v2e)), v2e["repeated_title_share"], color=C_ORANGE)
ax.set_xticks(range(len(v2e)), v2e["event_id"], fontsize=7)
ax.set_ylabel("Share of stories in repeated-title groups")
ax.set_xlabel("Event")
ax.set_title("V2 interim syndication signal: identical normalised headlines across stories")
save_fig(fig, "fig16_v2_interim_syndication_signal", "V2 syndication signal (repeated headlines)")

# =================================================================================================== flowcharts
def flow(ax, steps, title, color):
    ax.axis("off")
    ax.set_title(title, fontsize=9)
    n = len(steps)
    for i, s in enumerate(steps):
        y = 1 - (i + 0.5) / n
        ax.text(0.5, y, s, ha="center", va="center", fontsize=6.5, wrap=True,
                bbox=dict(boxstyle="round,pad=0.35", fc=color, ec="#333333", lw=0.6))
        if i < n - 1:
            ax.annotate("", xy=(0.5, 1 - (i + 1.5) / n + 0.035), xytext=(0.5, y - 0.035),
                        arrowprops=dict(arrowstyle="->", lw=0.8))


fig, axes = plt.subplots(1, 2, figsize=(7.8, 5.6))
flow(axes[0], ["10 events selected (anchor date, 7-day window)", "GDELT DOC 2.0 artlist (one query, capped 20/200)",
               f"{FACTS['v1_records']} records, 9 events (E004 empty)", "Text extraction (Trafilatura 2.2.0)",
               "Eligibility QC: 733 eligible, 26 excluded", "Syndication: 548 input groups / 517 content clusters",
               "AI-assisted S/F/D labels (researcher-approved)", "Frozen dataset (SHA-256 3f9c81f0…)",
               "Phase 3 statistics · Phase 4 ABS · Phase 5 RS features · Phase 6 exploratory"], "V1 pilot (complete)",
     "#e2e8f0")
flow(axes[1], ["10 events (event_list.csv, unchanged); windows anchor..+6 d",
               "Media Cloud, 2 fixed collections; per-event query choice (Batch 0 rule)",
               f"Discovery: raw pages saved ({FACTS['v2_hits']} hits so far)", "Article registry (canonical URL → article_id)",
               "Publisher retrieval (robots.txt respected) → Wayback fallback (technical failures only)",
               "Automated QC: language flag, type rules, REL-2 pre-screen (never excludes)",
               "Human relevance screening (random order per event-day)",
               "Exact / near-duplicate detection → syndication groups (decision log)",
               "Frame build → freeze manifests → Phase 2 annotation"], "V2 (Phase 1 in progress)", "#ebf8ff")
save_fig(fig, "fig01_dataset_construction_flow", "Dataset construction flow, V1 and V2")

# copy the two verified V1 distribution figures
for src, dst, title in (("reports/final_evidence/task4_figures_v2/figure1_SFD_distributions.png", "fig02a_v1_SFD_distributions.png",
                         "V1 S/F/D label distributions"),
                        ("reports/final_evidence/task4_figures_v2/figure2_SFD_by_event.png", "fig02b_v1_SFD_by_event.png",
                         "V1 S/F/D labels by event")):
    shutil.copy(p(src), FIG / dst)
    FIGS.append((dst, title))

# =================================================================================================== outputs
(OUT / "report_tables.md").write_text("\n\n".join(f"<!-- {k} -->\n{v}" for k, v in sorted(MD.items())), encoding="utf-8")
manifest = {"generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "seed": SEED,
            "script": "scripts/report_20261124/build_report_assets.py",
            "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "inputs": {k: hashlib.sha256((REPO / k).read_bytes()).hexdigest() for k in sorted(INPUTS)},
            "v2_live_tables_snapshot_utc": FACTS["v2_snapshot_utc"],
            "facts": FACTS, "figures": FIGS,
            "tables": sorted(f.name for f in TAB.glob("*.csv"))}
(OUT / "ASSET_MANIFEST.json").write_text(json.dumps(manifest, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
for name in ("v2_snapshot",):
    for t, df in snap.items():
        df.to_csv(snap_dir / f"{t}_snapshot.csv", index=False)
print(json.dumps(FACTS, indent=1, default=str))
print(len(FIGS), "figures;", len(MD), "tables")
