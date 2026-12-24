"""Report figures 1-2 (AI-assisted corpus labels). Run from the repository root:
python -I -B scripts/report_figures_20261122.py OUT_DIR      (OUT_DIR must not exist; inputs are read only)
Population as in Phase 3 (phase3_initial_analysis.py rules): final_eligibility_decision in {eligible,
eligible_with_quality_caveat}; final_S/F/D on 0-4; missing scores are not imputed. Figure 3 (pilot confusion
matrix) is deliberately not produced: annotator independence of the pilot is not verified (PRIOR-04)."""
import hashlib, json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

R = Path.cwd(); OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=False)
DATA = R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
df = pd.read_csv(DATA, low_memory=False)
df = df[df["final_eligibility_decision"].isin(["eligible", "eligible_with_quality_caveat"])].copy()
NAMES = {"final_S": "Sensationalism (S)", "final_F": "Framing (F)", "final_D": "Distortion / misalignment (D)"}
for s in NAMES:
    df[s] = pd.to_numeric(df[s], errors="coerce")
NOTE = "AI-assisted corpus labels (v0, 0-4 scale); not independent human annotation"
# Figure 1: distributions
rows = []
for s in NAMES:
    vc = df[s].value_counts().reindex(range(5), fill_value=0)
    n = int(df[s].notna().sum())
    for k, v in vc.items():
        rows.append({"construct": s, "score": k, "count": int(v), "n_scored": n, "percent": 100 * v / n})
f1 = pd.DataFrame(rows); f1.to_csv(OUT / "figure1_SFD_distributions_data.csv", index=False)
fig, ax = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
for a, s in zip(ax, NAMES):
    d = f1[f1.construct == s]
    a.bar(d.score, d.percent, color="#4c72b0")
    for x, (c, p) in enumerate(zip(d["count"], d.percent)):
        a.text(x, p + 1, str(c), ha="center", fontsize=8)
    a.set_title(f"{NAMES[s]}\n(n = {d.n_scored.iloc[0]})", fontsize=10); a.set_xticks(range(5)); a.set_xlabel("Score")
    a.set_ylim(0, 100)
ax[0].set_ylabel("Percent of scored records")
fig.suptitle("Figure 1. Score distributions, eligible records", fontsize=11)
fig.text(0.5, -0.02, NOTE + ". Bar labels: record counts.", ha="center", fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "figure1_SFD_distributions.png", dpi=300, bbox_inches="tight"); plt.close(fig)
# Figure 2: by event (stacked percent of each score; all events with eligible records; n shown; n < 20 marked)
rows = []
for s in NAMES:
    for e, g in df.groupby("event_id"):
        v = g[s].dropna(); n = len(v)
        for k in range(5):
            rows.append({"construct": s, "event_id": e, "score": k, "count": int((v == k).sum()), "n_scored": n,
                         "percent": 100 * (v == k).sum() / n if n else 0, "mean": v.mean(), "median": v.median(), "flag_n_below_20": n < 20})
f2 = pd.DataFrame(rows); f2.to_csv(OUT / "figure2_SFD_by_event_data.csv", index=False)
events = sorted(df.event_id.unique())
cols = ["#f7f7f7", "#cccccc", "#969696", "#525252", "#000000"]
fig, ax = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
for a, s in zip(ax, NAMES):
    d = f2[f2.construct == s]
    bottom = [0] * len(events)
    for k in range(5):
        vals = [d[(d.event_id == e) & (d.score == k)].percent.iloc[0] for e in events]
        a.bar(range(len(events)), vals, bottom=bottom, color=cols[k], edgecolor="black", linewidth=0.4, label=str(k))
        bottom = [b + v for b, v in zip(bottom, vals)]
    labels = [f"{e}\nn={d[d.event_id == e].n_scored.iloc[0]}{'*' if d[d.event_id == e].flag_n_below_20.iloc[0] else ''}" for e in events]
    a.set_xticks(range(len(events))); a.set_xticklabels(labels, fontsize=7); a.set_title(NAMES[s], fontsize=10)
ax[0].set_ylabel("Percent of scored records"); ax[2].legend(title="Score", fontsize=7, title_fontsize=8, loc="upper right", bbox_to_anchor=(1.22, 1))
fig.suptitle("Figure 2. Score distribution by event, eligible records", fontsize=11)
fig.text(0.5, -0.03, NOTE + ". * n < 20 (descriptive only; excluded from the six-event inferential tests).", ha="center", fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "figure2_SFD_by_event.png", dpi=300, bbox_inches="tight"); plt.close(fig)
meta = {"dataset_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest(), "eligible_records": int(len(df)),
        "n_scored": {s: int(df[s].notna().sum()) for s in NAMES}, "events": events,
        "figure3": "NOT PRODUCED: pilot annotator independence not verified; provenance discrepancy unresolved (PRIOR-04)"}
json.dump(meta, open(OUT / "FIGURES_METADATA.json", "w"), indent=1); print(json.dumps(meta, indent=1))
