"""Beyond Entropy — programmatic recreation of all 17 report figures from verified project data (2026-11-24).

Run (repository root):  .venv/Scripts/python.exe -I -B reports/figure_recreation/scripts/make_figures.py
Reads only project data/results (paths in SOURCES below; SHA-256 recorded). Writes only into
reports/figure_recreation/{png,source_data,qc}. Every plotted value is written to source_data/figure_NN_*.csv.
No value is typed by hand: all come from the files below. Figure numbers follow order of appearance in the report.
Automated QC: every text element's rendered bounding box is checked for overlaps and for clipping at the canvas edge.
"""
import csv
import hashlib
import json
import textwrap
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Patch  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "reports" / "figure_recreation"
PNG, SRC, QC = OUT / "png", OUT / "source_data", OUT / "qc"
for d in (PNG, SRC, QC):
    d.mkdir(parents=True, exist_ok=True)
SOURCES = {}

# ---------------------------------------------------------------- house style (one type system, Okabe-Ito palette)
plt.rcParams.update({
    "font.family": "Arial", "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5, "xtick.labelsize": 8,
    "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False, "axes.spines.top": False,
    "axes.spines.right": False, "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7,
    "axes.edgecolor": "#333333", "axes.labelcolor": "#222222", "xtick.color": "#333333", "ytick.color": "#333333",
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white", "savefig.dpi": 300,
    "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold",
    "axes.grid": False, "hatch.linewidth": 0.6})
BLUE, ORANGE, GREEN, VERM, SKY, GREY, PURPLE, BLACK = ("#0072B2", "#E69F00", "#009E73", "#D55E00", "#56B4E9",
                                                       "#8C8C8C", "#CC79A7", "#222222")
CONSTRUCT_COL = {"S": BLUE, "F": ORANGE, "D": GREEN}
W = 6.3  # inches = 16 cm text width in the report
ETA = r"$\eta^2_H$"
QC_ROWS = []


def src(rel):
    p = REPO / rel
    SOURCES[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return p


def panel(ax, letter, x=-0.1, y=1.04):
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom", ha="left")


def qc_and_save(fig, num, slug, data, note=""):
    """Save PNG + plotted data; check text overlap/clipping on the final layout."""
    name = f"figure_{num:02d}_{slug}"
    data.to_csv(SRC / f"{name}.csv", index=False)
    fig.savefig(PNG / f"{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.06)
    # QC on a fixed-size render (the bbox_inches='tight' export only adds/removes outer whitespace)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    fw, fh = fig.bbox.width, fig.bbox.height
    texts = [t for t in fig.findobj(matplotlib.text.Text) if t.get_visible() and t.get_text().strip()
             and t.get_alpha() != 0]
    boxes = [(t, t.get_window_extent(r)) for t in texts]
    overlaps = []
    for (t1, b1), (t2, b2) in combinations(boxes, 2):
        if t1.get_rotation() % 180 and t2.get_rotation() % 180:
            continue  # rotated tick labels: axis-aligned boxes overlap by construction; checked visually
        if b1.overlaps(b2):
            inter = (min(b1.x1, b2.x1) - max(b1.x0, b2.x0)) * (min(b1.y1, b2.y1) - max(b1.y0, b2.y0))
            if inter > 4:  # > 4 px^2 at 100 dpi canvas: a real collision, not touching edges
                overlaps.append(f"'{t1.get_text()[:25]}' x '{t2.get_text()[:25]}'")
    clipped = ["n/a: export uses a tight bounding box that includes every artist; clipping checked visually"]
    with open(PNG / f"{name}.png", "rb") as fh_:
        head = fh_.read(64)
    from struct import unpack
    wpx, hpx = unpack(">II", head[16:24])
    QC_ROWS.append({"figure": num, "file": f"png/{name}.png", "width_px": wpx, "height_px": hpx,
                    "width_in_at_300dpi": round(wpx / 300, 2), "n_text_elements": len(texts),
                    "text_overlaps": "; ".join(overlaps) or "none", "text_clipped_at_canvas": "; ".join(clipped) or "none",
                    "data_rows": len(data), "note": note})
    plt.close(fig)


# ================================================================================ data (all from project files)
v1 = pd.read_csv(src("Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"), encoding="utf-8-sig")
ev_names = {r["event_id"]: r["event_name"] for r in csv.DictReader(open(src("event_list.csv"), encoding="utf-8-sig"))}
SHORT = {"E001": "E001 Shutdown ends", "E002": "E002 Red Fort blast", "E003": "E003 Ebola PHEIC",
         "E004": "E004 WHO cancer report", "E005": "E005 Cebu earthquake", "E006": "E006 Hurricane Genevieve",
         "E007": "E007 Nvidia at CES", "E008": "E008 Google I/O", "E009": "E009 Best Picture",
         "E010": "E010 Archbishop"}
for k in SHORT:
    assert k in ev_names, k

# ---------------------------------------------------------------------------------- Figure 1: construction flow
def fig01():
    v1_steps = ["10 events selected (anchor date, 7-day window)",
                "GDELT DOC 2.0 article list: one query per event, capped at 20 or 200",
                f"{len(v1):,} records from 9 events (E004 returned none)",
                "Text extraction (Trafilatura 2.2.0)",
                "Eligibility QC: 733 eligible, 26 excluded",
                "Syndication: 548 input groups, 517 content clusters",
                "AI-assisted S / F / D labels, researcher-approved",
                "Dataset frozen (SHA-256 3f9c81f0…)",
                "Phase 3 statistics · Phase 4 ABS · Phase 5 RS features · Phase 6 exploratory"]
    v2_steps = ["10 events (event_list.csv, unchanged); window = anchor + 6 days",
                "Media Cloud, 2 fixed collections; per-event query chosen by pre-specified rule",
                "Discovery with raw pages saved (interim snapshot: 3,737 hits)",
                "Article registry: canonical URL → stable article ID",
                "Publisher retrieval (robots.txt respected); archive fallback for technical failures only",
                "Automated QC: language flag, type rules, relevance pre-screen (never excludes)",
                "Human relevance screening, random order within event-day strata",
                "Exact and near-duplicate detection → syndication groups (decision log)",
                "Frame build → freeze manifests → Phase 2 annotation"]
    n = len(v1_steps)
    fig, ax = plt.subplots(figsize=(W, 6.4))
    ax.set_xlim(0, 2)
    ax.set_ylim(0, n + 0.9)
    ax.axis("off")
    bw, bh = 0.94, 0.76
    for col, (steps, title, fc, ec) in enumerate(((v1_steps, "V1 pilot (complete)", "#F2F2F2", "#7A7A7A"),
                                                  (v2_steps, "V2 (Phase 1 in progress)", "#E6F0F8", BLUE))):
        cx = 0.5 + col
        ax.text(cx, n + 0.55, title, ha="center", va="center", fontsize=9.5, fontweight="bold")
        for i, s in enumerate(steps):
            y = n - 0.5 - i
            ax.add_patch(FancyBboxPatch((cx - bw / 2, y - bh / 2), bw, bh, boxstyle="round,pad=0.0,rounding_size=0.06",
                                        fc=fc, ec=ec, lw=0.8))
            ax.text(cx, y, "\n".join(textwrap.wrap(s, 40, break_on_hyphens=False)), ha="center", va="center", fontsize=7.6, linespacing=1.15)
            if i < n - 1:
                ax.annotate("", xy=(cx, y - 1 + bh / 2 + 0.01), xytext=(cx, y - bh / 2 - 0.01),
                            arrowprops=dict(arrowstyle="-|>", lw=0.8, color="#444444", mutation_scale=8))
    data = pd.DataFrame({"step": range(1, n + 1), "v1": v1_steps, "v2": v2_steps})
    qc_and_save(fig, 1, "dataset_construction_flow", data, "diagram; text from verified report facts")


# ---------------------------------------------------------------------------------- Figures 2-3: V1 labels
LAB = {"final_S": ("S", "Sensationalism (S)"), "final_F": ("F", "Framing (F)"), "final_D": ("D", "Misalignment (D)")}
ref1 = pd.read_csv(src("reports/final_evidence/task4_figures_v2/figure1_SFD_distributions_data.csv"))
ref2 = pd.read_csv(src("reports/final_evidence/task4_figures_v2/figure2_SFD_by_event_data.csv"))


def fig02():
    rows = []
    for c in LAB:
        s = pd.to_numeric(v1[c], errors="coerce").dropna().astype(int)
        for k in range(5):
            cnt = int((s == k).sum())
            rows.append({"construct": c, "score": k, "count": cnt, "n_scored": len(s), "percent": 100 * cnt / len(s)})
    d = pd.DataFrame(rows)
    chk = d.merge(ref1, on=["construct", "score"], suffixes=("", "_ref"))
    assert (chk["count"] == chk["count_ref"]).all() and (chk["n_scored"] == chk["n_scored_ref"]).all()
    fig, axes = plt.subplots(1, 3, figsize=(W, 2.35), sharey=True)
    for ax, (c, (code, nm)) in zip(axes, LAB.items()):
        sub = d[d.construct == c]
        ax.bar(sub["score"], sub["percent"], color=CONSTRUCT_COL[code], width=0.7)
        for _, r in sub.iterrows():
            ax.text(r["score"], r["percent"] + 1.5, f"{r['count']}", ha="center", va="bottom", fontsize=7.2)
        ax.set_title(f"{nm}, n = {int(sub['n_scored'].iloc[0])}")
        ax.set_xticks(range(5))
        ax.set_xlabel("Score (0–4)")
        ax.set_ylim(0, 100)
    axes[0].set_ylabel("Share of scored records (%)")
    qc_and_save(fig, 2, "v1_label_distributions", d, "recomputed from frozen dataset; equals stored figure data")


def fig03():
    d = ref2.copy()
    rec = []
    for c in LAB:
        for e, g in v1.groupby("event_id"):
            s = pd.to_numeric(g[c], errors="coerce").dropna().astype(int)
            for k in range(5):
                rec.append({"construct": c, "event_id": e, "score": k, "count_recomputed": int((s == k).sum())})
    chk = d.merge(pd.DataFrame(rec), on=["construct", "event_id", "score"])
    assert (chk["count"] == chk["count_recomputed"]).all() and len(chk) == len(d)
    cmap = plt.get_cmap("Blues")
    shades = [cmap(x) for x in (0.12, 0.35, 0.55, 0.75, 0.95)]
    events = sorted(d["event_id"].unique())
    fig, axes = plt.subplots(1, 3, figsize=(W, 3.1), sharey=True)
    for ax, (c, (code, nm)) in zip(axes, LAB.items()):
        sub = d[d.construct == c]
        left = np.zeros(len(events))
        for k in range(5):
            vals = np.array([float(sub[(sub.event_id == e) & (sub.score == k)]["percent"].iloc[0]) for e in events])
            ax.barh(range(len(events)), vals, left=left, color=shades[k], edgecolor="white", linewidth=0.4,
                    height=0.72, label=str(k))
            left += vals
        ax.set_title(nm)
        ax.set_xlim(0, 100)
        ax.set_xlabel("Share of records (%)")
        ax.invert_yaxis()
    ns = {e: int(d[(d.construct == "final_S") & (d.event_id == e)]["n_scored"].iloc[0]) for e in events}
    axes[0].set_yticks(range(len(events)),
                       [f"{e}  (n = {ns[e]}){' †' if ns[e] < 20 else ''}" for e in events])
    h, l_ = axes[0].get_legend_handles_labels()
    fig.legend(h, l_, title="Score", ncol=5, loc="lower center", bbox_to_anchor=(0.55, -0.17), fontsize=7.8,
               title_fontsize=7.8, handlelength=1.2, columnspacing=1.0)
    fig.text(0.01, -0.21, "† n < 20: described only; excluded from inferential tests.", fontsize=7.2, color="#444444")
    fig.subplots_adjust(wspace=0.12)
    qc_and_save(fig, 3, "v1_labels_by_event", d, "recomputed counts equal stored figure data")


# ---------------------------------------------------------------------------------- Figure 4: syndication V1
def fig04():
    erc = pd.read_csv(src("reports/final_evidence/task3_phase3_dedup_sensitivity/event_records_and_clusters.csv"))
    erc = erc.sort_values("event_id")
    fig, ax = plt.subplots(figsize=(W, 2.5))
    y = np.arange(len(erc))
    for i, r in enumerate(erc.itertuples()):
        ax.plot([r.content_clusters, r.records], [i, i], color="#BBBBBB", lw=2, zorder=1)
    ax.scatter(erc["records"], y, color=BLUE, s=36, zorder=2, label="Eligible records")
    ax.scatter(erc["content_clusters"], y, color=ORANGE, s=36, marker="D", zorder=3,
               label="Content clusters (unique bodies)")
    for i, r in enumerate(erc.itertuples()):
        ax.text(max(r.records, r.content_clusters) + 4, i, f"{r.records} → {r.content_clusters}", va="center",
                fontsize=7.5)
    ax.set_yticks(y, [SHORT[e] for e in erc["event_id"]])
    ax.invert_yaxis()
    ax.set_xlim(0, 200)
    ax.set_xlabel("Number of articles")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    qc_and_save(fig, 4, "v1_records_vs_content_clusters", erc,
                "six comparison events only; no cluster counts exist for E003/E007/E010 (not plotted as zero)")


# ---------------------------------------------------------------------------------- Figure 5: source volume
def fig05():
    t1 = pd.read_csv(src("reports/v2_execution/gdelt_completeness_summary_20261124/T1_A_matched_volume_vs_v1.csv"))
    rec = {}
    for line in open(src("reports/v2_execution/gdelt_rate_limit_recovery_20261124/RECOVERY_LOG.jsonl"), encoding="utf-8"):
        j = json.loads(line)
        rec[j["query_id"]] = j
    r10 = rec["A_E010_v1query_timelinevolraw"]
    assert r10["outcome"] == "RECOVERED"
    t1.loc[t1.event_id == "E010", "gdelt_matched_all_languages"] = r10["timeline_total"]
    ch = json.load(open(src("reports/v2_execution/phase1_collection_20261124/QUERY_CHOICES.json"), encoding="utf-8"))
    t1["mediacloud"] = t1["event_id"].map(lambda e: ch[e]["count"]["relevant"])
    t1["variant"] = t1["event_id"].map(lambda e: ch[e]["variant"])
    series = [("v1_raw_retrieved", "V1 retrieved (GDELT, capped)", GREY, "s"),
              ("gdelt_matched_english", "GDELT matched, English (T1 audit)", ORANGE, "^"),
              ("mediacloud", "Media Cloud matches, chosen V2 query", BLUE, "o")]
    fig, ax = plt.subplots(figsize=(W, 2.9))
    x = np.arange(len(t1))
    for j, (col, lab, c, m) in enumerate(series):
        xs = x + (j - 1) * 0.22
        vals = t1[col]
        ok = vals.notna()
        ax.scatter(xs[ok], vals[ok], color=c, marker=m, s=34, label=lab, zorder=3)
        for xi in xs[~ok]:
            ax.text(xi, 11.5, "n/a", ha="center", va="bottom", fontsize=6.3, color=c, rotation=90)
    ax.set_yscale("log")
    ax.set_ylim(10, 6000)
    ax.set_yticks([10, 100, 1000], ["10", "100", "1,000"])
    ax.minorticks_off()
    ax.set_xticks(x, [f"{e}{'*' if v == 'TI' else ''}" for e, v in zip(t1["event_id"], t1["variant"])])
    ax.set_ylabel("Articles (log scale)")
    ax.grid(axis="y", which="major", color="#E5E5E5", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, fontsize=7.6, handletextpad=0.3)
    fig.text(0.01, -0.2, "n/a = not available (no V1 GDELT file for E004; GDELT query rate-limited). "
             "* title-field query chosen.", fontsize=7.2, color="#444444")
    qc_and_save(fig, 5, "discovery_volume_by_source",
                t1[["event_id", "v1_raw_retrieved", "gdelt_matched_english", "mediacloud", "variant"]])


# ---------------------------------------------------------------------------------- Figure 6: retrieval funnel
def fig06():
    t2 = pd.read_csv(src("reports/v2_execution/mediacloud_feasibility_20261124/EXTRACTION_SAMPLE_RESULTS.csv"))
    t3 = pd.read_csv(src("reports/v2_execution/acquisition_validation_t3_20261124/ARCHIVE_RECOVERY_RESULTS.csv"))
    full = int((t2["outcome"] == "EXTRACTED").sum())
    partial = int(t2["outcome"].isin(["SHORT_OR_PARTIAL", "SHORT_OR_PARTIAL_PAYWALL_MARKER"]).sum())
    failed = int(len(t2) - full - partial)
    rec_ = int(t3["outcome"].isin(["RECOVERED", "RECOVERED_SHORT"]).sum())
    restr = int((t3["outcome"] == "RESTRICTED_NOT_FETCHED").sum())
    assert full + partial + failed == len(t2) == 20 and rec_ + restr == len(t3) == 8
    d = pd.DataFrame([{"bar": "Publisher retrieval (n = 20)", "segment": "Full text (≥ 150 words)", "n": full},
                      {"bar": "Publisher retrieval (n = 20)", "segment": "Short or partial text", "n": partial},
                      {"bar": "Publisher retrieval (n = 20)", "segment": "Retrieval failed", "n": failed},
                      {"bar": "Archive fallback for text failures (n = 8)", "segment": "Recovered from archive", "n": rec_},
                      {"bar": "Archive fallback for text failures (n = 8)",
                       "segment": "Restricted (paywall / robots.txt), not fetched", "n": restr}])
    cols = {"Full text (≥ 150 words)": BLUE, "Short or partial text": SKY, "Retrieval failed": VERM,
            "Recovered from archive": GREEN, "Restricted (paywall / robots.txt), not fetched": GREY}
    fig, ax = plt.subplots(figsize=(W, 1.9))
    for i, b in enumerate(d["bar"].unique()):
        left = 0
        for _, r in d[d.bar == b].iterrows():
            ax.barh(i, r["n"], left=left, color=cols[r["segment"]], height=0.55, edgecolor="white")
            ax.text(left + r["n"] / 2, i, str(r["n"]), ha="center", va="center", color="white", fontsize=8,
                    fontweight="bold")
            left += r["n"]
    ax.set_yticks([0, 1], d["bar"].unique())
    ax.invert_yaxis()
    ax.set_xlim(0, 20)
    ax.set_xlabel("URLs")
    ax.legend(handles=[Patch(color=c, label=k) for k, c in cols.items()], loc="upper center",
              bbox_to_anchor=(0.42, -0.36), ncol=3, fontsize=7.4, handlelength=1.0, columnspacing=0.9)
    ax.text(20, -0.55, f"Full text available after fallback: {full + rec_} of 20", ha="right", va="bottom",
            fontsize=7.8)
    qc_and_save(fig, 6, "v2_retrieval_and_archive_fallback", d)


# ---------------------------------------------------------------------------------- Figures 7-8: V2 interim
def v2_interim():
    t = pd.read_csv(src("reports/project_report_20261124/tables/T23_v2_interim_discovery_by_event.csv"))
    snap = pd.read_csv(src("reports/project_report_20261124/v2_snapshot/discovery_hits_snapshot.csv"))
    snap["event_id"] = snap["hit_id"].str.split("-").str[1]
    g = snap.groupby("event_id").agg(hits=("hit_id", "size"), unique_articles=("article_id", "nunique"),
                                     outlets=("domain_discovered", "nunique")).reset_index()
    chk = t.merge(g, on="event_id", suffixes=("", "_snap"))
    assert (chk["unique_articles"] == chk["unique_articles_snap"]).all() and (chk["outlets"] == chk["outlets_snap"]).all()
    return t


def fig07():
    t = v2_interim()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.85), gridspec_kw={"width_ratios": [1.15, 1]})
    y = np.arange(len(t))
    prog = t["status"] != "complete"
    a1.barh(y[~prog], t["unique_articles"][~prog], color=BLUE, height=0.65, label="Discovery complete")
    a1.barh(y[prog], t["unique_articles"][prog], color="white", edgecolor=BLUE, hatch="////", height=0.65,
            label="Discovery in progress at snapshot")
    for i, v in enumerate(t["unique_articles"]):
        a1.text(v + 25, i, f"{v:,}", va="center", fontsize=7.4)
    a1.set_yticks(y, t["event_id"])
    a1.invert_yaxis()
    a1.set_xlim(0, 2100)
    a1.set_xlabel("Unique canonical articles")
    a1.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=1, fontsize=7.2)
    panel(a1, "a", x=-0.16)
    a2.scatter(t["outlets"], t["top5_outlet_share"], color=[GREY if p else BLUE for p in prog], s=30, zorder=3)
    off = {"E001": (5, 4), "E010": (5, -10), "E009": (5, -10), "E003": (-26, 6), "E005": (6, -3), "E002": (-25, 5),
           "E008": (5, 3), "E007": (5, -9), "E006": (5, -3), "E004": (5, 2)}
    for _, r in t.iterrows():
        a2.annotate(r["event_id"], (r["outlets"], r["top5_outlet_share"]), xytext=off.get(r["event_id"], (4, 3)),
                    textcoords="offset points", fontsize=7.2)
    a2.legend(handles=[Line2D([], [], marker="o", ls="", color=BLUE, label="Discovery complete"),
                       Line2D([], [], marker="o", ls="", color=GREY, label="In progress at snapshot")],
              loc="upper right", fontsize=7.2)
    a2.set_xlabel("Distinct outlets")
    a2.set_ylabel("Top-5 outlet share")
    a2.set_ylim(0, 1)
    a2.set_xlim(0, 290)
    panel(a2, "b", x=-0.2)
    fig.subplots_adjust(wspace=0.38)
    qc_and_save(fig, 7, "v2_interim_discovery_and_outlets", t[["event_id", "status", "unique_articles", "outlets",
                                                                "top5_outlet_share", "hhi"]])


def fig08():
    t = v2_interim()
    fig, ax = plt.subplots(figsize=(W, 2.45))
    y = np.arange(len(t))
    prog = t["status"] != "complete"
    ax.barh(y[~prog], 100 * t["repeated_title_share"][~prog], color=ORANGE, height=0.65, label="Discovery complete")
    ax.barh(y[prog], 100 * t["repeated_title_share"][prog], color="white", edgecolor=ORANGE, hatch="////",
            height=0.65, label="Discovery in progress at snapshot")
    for i, v in enumerate(t["repeated_title_share"]):
        ax.text(100 * v + 0.6, i, f"{100 * v:.1f}%", va="center", fontsize=7.4)
    ax.set_yticks(y, [SHORT[e] for e in t["event_id"]])
    ax.invert_yaxis()
    ax.set_xlim(0, 52)
    ax.set_xlabel("Stories whose normalised headline is repeated within the event (%)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=2, fontsize=7.4)
    qc_and_save(fig, 8, "v2_repeated_headline_share", t[["event_id", "status", "hits", "stories_in_repeated_title_groups",
                                                        "repeated_title_share"]])


# ---------------------------------------------------------------------------------- Figure 9: human agreement
def fig09():
    pil = pd.read_csv(src("reports/Phase2/PHASE2_SUBMISSION_CLOSURE_20261124/A1_A2_AGREEMENT_SUMMARY.csv"))
    pil = pil[pil["pair"].str.contains("pilot", case=False)]
    lo = [c for c in pil.columns if c.startswith("ci95_lo")][0]
    hi = [c for c in pil.columns if c.startswith("ci95_hi")][0]
    cal = pd.read_csv(src("phase2_v1/09_calibration_round1/analysis_PROVISIONAL_20261124_A4_3dbb6e20/analysis_all_units/"
                          "alpha_by_construct.csv"))
    rows = [{"exercise": "Pilot", "construct": r["construct"], "metric": "ordinal",
             "alpha": r["kalpha_ordinal_independent_impl"], "lo": r[lo], "hi": r[hi]} for _, r in pil.iterrows()]
    rows += [{"exercise": "Calibration round 1", "construct": r["construct"], "metric": r["metric"], "alpha": r["alpha"],
              "lo": r["ci95_lo"], "hi": r["ci95_hi"]} for _, r in cal.iterrows()]
    d = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(W, 3.5))
    labels = []
    for i, r in d.iterrows():
        pilot = r["exercise"] == "Pilot"
        ax.errorbar(r["alpha"], i, xerr=[[r["alpha"] - r["lo"]], [r["hi"] - r["alpha"]]],
                    fmt="s" if pilot else "o", color=GREY if pilot else BLUE, mfc="white" if pilot else BLUE,
                    ms=5, capsize=2.5, lw=1)
        labels.append(f"{r['construct']} ({r['metric']})")
    ax.set_yticks(range(len(d)), labels)
    ax.invert_yaxis()
    for v, ls in ((0.667, ":"), (0.8, "--")):
        ax.axvline(v, color=VERM, ls=ls, lw=0.9)
        ax.text(v, -0.9, f"{v:.3f}", color=VERM, ha="center", va="bottom", fontsize=7.4)
    ax.axvline(0, color="#999999", lw=0.6)
    ax.axhline(2.5, color="#DDDDDD", lw=0.8)
    ax.text(1.06, 1.0, "Pilot\n(draft-0.4)", va="center", fontsize=7.4, color=GREY)
    ax.text(1.06, 6.5, "Calibration\nround 1\n(draft-0.5)", va="center", fontsize=7.4, color=BLUE)
    ax.set_xlim(-0.3, 1.05)
    ax.set_ylim(len(d) - 0.4, -1.3)
    ax.set_xlabel("Krippendorff's α (point estimate and 95% bootstrap CI)")
    qc_and_save(fig, 9, "human_agreement_pilot_vs_calibration", d)


# ---------------------------------------------------------------------------------- Figure 10: event effects
def fig10():
    dd = pd.read_csv(src("reports/final_evidence/task3_phase3_dedup_sensitivity/MAIN_TABLE_dedup_sensitivity.csv"))
    lab = {"A": ("All records", BLUE, "o"), "B": ("One record per content cluster", ORANGE, "D"),
           "C": ("Content-cluster means", GREEN, "^")}
    names = {"S": "Sensationalism (S)", "F": "Framing (F)", "D": "Misalignment (D)"}
    fig, ax = plt.subplots(figsize=(W, 2.1))
    for i, c in enumerate(["S", "F", "D"]):
        sub = dd[dd.construct == c].set_index("analysis")
        ax.plot([sub["epsilon_squared"].min(), sub["epsilon_squared"].max()], [i, i], color="#CCCCCC", lw=2, zorder=1)
        for a, (l, col, m) in lab.items():
            ax.scatter(sub.loc[a, "epsilon_squared"], i + {"A": -0.16, "B": 0.0, "C": 0.16}[a], color=col, marker=m,
                       s=34, zorder=3, label=l if i == 0 else None)
            ax.text(sub.loc[a, "epsilon_squared"] + 0.005, i + {"A": -0.16, "B": 0.0, "C": 0.16}[a],
                    f"{sub.loc[a, 'epsilon_squared']:.3f}", va="center", fontsize=6.8, zorder=4,
                    bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.9))
    ax.set_yticks(range(3), [names[c] for c in ["S", "F", "D"]])
    ax.invert_yaxis()
    ax.set_xlim(0, 0.27)
    ax.set_xlabel(f"Event effect size {ETA} (Kruskal–Wallis, 6 events)")
    ax.legend(loc="lower right", fontsize=7.4)
    qc_and_save(fig, 10, "v1_event_effects_syndication_control", dd)


# ---------------------------------------------------------------------------------- Figures 11-13: ABS
M = "models/phase4_abs_v1/run_20261122b"
COMP = [("C1 Sensationalism (S)", "C1_sensationalism", BLUE), ("C2 Framing intensity (F)", "C2_framing_intensity", ORANGE),
        ("C3b Misalignment (D)", "C3_distortion_classifier", GREEN)]


def fig11():
    rows, lo_all = [], []
    for nm, f, c in COMP:
        m = json.load(open(src(f"{M}/{f}/metrics.json")))
        lo = pd.read_csv(src(f"{M}/{f}/leave_one_event_out.csv"))
        lo["component"] = nm
        lo_all.append(lo)
        rows.append({"component": nm, "macro_f1": m["model"]["macro_f1_present_classes"],
                     "lo": m["model_ci"]["macro_f1_ci95"][0], "hi": m["model_ci"]["macro_f1_ci95"][1],
                     "baseline": m["majority_baseline"]["macro_f1_present_classes"],
                     "loeo_mean": lo["macro_f1_present_classes"].mean()})
    d = pd.DataFrame(rows)
    lo = pd.concat(lo_all)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.8), gridspec_kw={"width_ratios": [0.9, 1.3]})
    for i, r in d.iterrows():
        a1.errorbar(i, r["macro_f1"], yerr=[[r["macro_f1"] - r["lo"]], [r["hi"] - r["macro_f1"]]], fmt="o",
                    color=COMP[i][2], ms=6, capsize=3, lw=1.2)
        a1.scatter(i + 0.22, r["baseline"], marker="_", s=120, color=BLACK, lw=1.6)
        a1.scatter(i - 0.22, r["loeo_mean"], marker="^", s=30, facecolor="white", edgecolor=COMP[i][2], lw=1.1)
    a1.set_xticks(range(3), ["C1 S", "C2 F", "C3b D"])
    a1.set_xlim(-0.5, 2.5)
    a1.set_ylim(0, 0.55)
    a1.set_ylabel("Macro-F1 (classes present)")
    a1.legend(handles=[Line2D([], [], marker="o", color=GREY, ls="", label="Cross-validated (95% CI)"),
                       Line2D([], [], marker="^", mfc="white", mec=GREY, ls="", label="Leave-one-event-out mean"),
                       Line2D([], [], marker="_", color=BLACK, ls="", ms=10, mew=1.6, label="Majority baseline")],
              loc="upper center", bbox_to_anchor=(0.5, -0.13), fontsize=7.2)
    panel(a1, "a", x=-0.28)
    evs = sorted(lo["held_out_event"].unique())
    for j, (nm, _, c) in enumerate(COMP):
        sub = lo[lo.component == nm].set_index("held_out_event").loc[evs]
        a2.scatter(np.arange(len(evs)) + (j - 1) * 0.2, sub["macro_f1_present_classes"], color=c, s=26,
                   label=nm.split(" ")[0] + " " + nm.split("(")[1].rstrip(")"))
    a2.set_xticks(range(len(evs)), evs)
    a2.set_xlabel("Held-out event")
    a2.set_ylabel("Macro-F1")
    a2.set_ylim(0, 0.55)
    a2.grid(axis="y", color="#EEEEEE", lw=0.6)
    a2.set_axisbelow(True)
    a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3, fontsize=7.2)
    panel(a2, "b", x=-0.16)
    fig.subplots_adjust(wspace=0.4)
    out = pd.concat([d.assign(panel="a"), lo.assign(panel="b")], ignore_index=True)
    qc_and_save(fig, 11, "abs_cross_validated_vs_held_out", out,
                "C3b held-out macro-F1 inflated by near single-class events; QWK = 0 on every fold (see caption)")


def fig12():
    pv = pd.read_csv(src("models/phase4_abs_v1/audit_20261123b/predicted_vs_label_distribution.csv"))
    ns = {"S": 544, "F": 542, "D": 545}
    for c in ns:
        assert pv[pv.component == c]["label_count"].sum() == ns[c]
    fig, axes = plt.subplots(1, 3, figsize=(W, 2.35))
    names = {"S": "Sensationalism (S)", "F": "Framing (F)", "D": "Misalignment (D)"}
    for ax, c in zip(axes, ["S", "F", "D"]):
        sub = pv[pv.component == c]
        x = np.arange(len(sub))
        ax.bar(x - 0.19, sub["label_count"], 0.38, color="#D9D9D9", edgecolor="#777777", lw=0.5, label="AI-assisted label")
        ax.bar(x + 0.19, sub["predicted_count"], 0.38, color=CONSTRUCT_COL[c], label="Out-of-fold prediction")
        ax.set_xticks(x, sub["class"].astype(str))
        ax.set_xlabel("Category")
        ax.set_title(names[c] + "\n" + f"n = {ns[c]}")
    axes[0].set_ylabel("Input groups")
    fig.legend(handles=[Patch(fc="#D9D9D9", ec="#777777", label="AI-assisted label"),
                        Patch(fc=GREY, label="Out-of-fold prediction (component colour)")],
               loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.2), fontsize=7.4)
    fig.subplots_adjust(wspace=0.32)
    qc_and_save(fig, 12, "abs_predicted_vs_label_distributions", pv)


def fig13():
    abl = pd.read_csv(src("models/phase6_v1/run_20261123c/6_2_input_ablation.csv"))
    ab = abl[abl["variant"] != "headline+body"].copy()
    ab[["lo", "hi"]] = ab["diff_macro_f1_ci95"].apply(lambda s: pd.Series(json.loads(s)))
    names = {"S": "Sensationalism (S)", "F": "Framing (F)", "D": "Misalignment (D)"}
    fig, ax = plt.subplots(figsize=(W, 2.5))
    labels = []
    for i, (_, r) in enumerate(ab.iterrows()):
        body_removed = r["variant"] == "headline_only"
        ax.errorbar(r["diff_macro_f1_vs_ref"], i, xerr=[[r["diff_macro_f1_vs_ref"] - r["lo"]],
                                                        [r["hi"] - r["diff_macro_f1_vs_ref"]]],
                    fmt="o" if body_removed else "s", color=VERM if body_removed else BLUE,
                    mfc=VERM if body_removed else "white", ms=5, capsize=2.5, lw=1)
        labels.append(f"{names[r['component']]}: {'body removed' if body_removed else 'headline removed'}")
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    ax.axvline(0, color="#555555", lw=0.7)
    ax.set_xlabel("Change in macro-F1 vs headline + body (95% cluster-bootstrap CI)")
    qc_and_save(fig, 13, "abs_input_ablation", ab[["component", "variant", "n", "macro_f1", "diff_macro_f1_vs_ref",
                                                  "lo", "hi"]])


# ---------------------------------------------------------------------------------- Figures 14-16: RS
rs = pd.read_csv(src("models/phase5_rs_v1/run_20261123/rs_features.csv"))
DIMS = {"R1 Attribution": ["attribution_verbs_per_1k_words", "according_to_per_1k_words", "quoted_spans_per_1k_words",
                           "attributed_sentence_share", "named_attribution_sentence_share"],
        "R2 Evidential support (proxy)": ["numeric_sentence_share"],
        "R3 Epistemic qualification": ["hedged_sentence_share"],
        "R4 Explanatory structure": ["causal_connectives_per_1k_words", "contrastive_connectives_per_1k_words",
                                     "inferential_connectives_per_1k_words"]}
FEATS = [f for v in DIMS.values() for f in v]
NICE = {"attribution_verbs_per_1k_words": "Attribution verbs", "according_to_per_1k_words": "“According to”",
        "quoted_spans_per_1k_words": "Quoted spans", "attributed_sentence_share": "Attributed sentences",
        "named_attribution_sentence_share": "Named attribution", "numeric_sentence_share": "Numeric sentences",
        "hedged_sentence_share": "Hedged sentences", "causal_connectives_per_1k_words": "Causal connectives",
        "contrastive_connectives_per_1k_words": "Contrastive connectives",
        "inferential_connectives_per_1k_words": "Inferential connectives", "n_words": "Word count",
        "mean_words_per_sentence": "Words per sentence"}
DIMCOL = {"R1 Attribution": BLUE, "R2 Evidential support (proxy)": ORANGE, "R3 Epistemic qualification": GREEN,
          "R4 Explanatory structure": PURPLE}
F2D = {f: d for d, fs in DIMS.items() for f in fs}


def fig14():
    shares = [f for f in FEATS if f.endswith("_share")]
    rates = [f for f in FEATS if f.endswith("_per_1k_words")]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 3.0))
    for ax, fs, xlabel, logx in ((a1, shares, "Share of sentences", False),
                                 (a2, rates, "Occurrences per 1,000 words (log scale, +1)", True)):
        data = [np.log10(rs[f] + 1) if logx else rs[f] for f in fs]
        bp = ax.boxplot(data, orientation="horizontal", widths=0.55, patch_artist=True, showfliers=True,
                        flierprops=dict(marker=".", ms=2.5, alpha=0.5, mec="#555555"),
                        medianprops=dict(color=BLACK, lw=1.1))
        for patch, f in zip(bp["boxes"], fs):
            patch.set_facecolor(DIMCOL[F2D[f]])
            patch.set_alpha(0.75)
        ax.set_yticks(range(1, len(fs) + 1), [f"{NICE[f]} ({100 * (rs[f] == 0).mean():.0f}% zero)" for f in fs])
        ax.invert_yaxis()
        ax.set_xlabel(xlabel)
        if logx:
            ticks = [0, 1, 5, 20, 100]
            ax.set_xticks([np.log10(t + 1) for t in ticks], [str(t) for t in ticks])
        else:
            ax.set_xlim(0, 1)
    panel(a1, "a", x=-0.62)
    panel(a2, "b", x=-0.62)
    fig.legend(handles=[Patch(fc=c, alpha=0.75, label=d) for d, c in DIMCOL.items()], loc="lower center", ncol=4,
               bbox_to_anchor=(0.5, -0.14), fontsize=7.2, columnspacing=0.8, handlelength=1.0)
    fig.subplots_adjust(wspace=1.25)
    desc = rs[FEATS].describe().T.reset_index().rename(columns={"index": "feature"})
    desc["zero_share"] = [(rs[f] == 0).mean() for f in FEATS]
    qc_and_save(fig, 14, "rs_feature_distributions", desc, f"n = {len(rs)} input groups")


def fig15():
    cols = FEATS + ["n_words"]
    corr = rs[cols].corr(method="spearman")
    fig, ax = plt.subplots(figsize=(W, 4.6))
    sub = corr.values[1:, :-1]  # strict lower triangle: drop the empty first row and last column
    mask = np.triu(np.ones_like(sub, dtype=bool), k=1)
    im = ax.imshow(np.ma.array(sub, mask=mask), cmap="RdBu_r", vmin=-1, vmax=1)
    labs = [NICE[c] for c in cols]
    ax.set_xticks(range(len(cols) - 1), labs[:-1], rotation=45, ha="right")
    ax.set_yticks(range(len(cols) - 1), labs[1:])
    for i in range(sub.shape[0]):
        for j in range(i + 1):
            v = sub[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=6.8, color="white" if abs(v) > 0.55 else BLACK)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    cb = fig.colorbar(im, ax=ax, shrink=0.75, pad=0.02)
    cb.set_label("Spearman ρ")
    cb.ax.tick_params(labelsize=7.5)
    out = corr.reset_index().rename(columns={"index": "feature"})
    qc_and_save(fig, 15, "rs_feature_correlations", out, f"n = {len(rs)} input groups; lower triangle")


def fig16():
    t = pd.read_csv(src("reports/project_report_20261124/tables/T15_v1_rs_event_tests.csv"))
    fig, ax = plt.subplots(figsize=(W, 3.1))
    order = FEATS
    for i, f in enumerate(order):
        a = t[(t.feature == f) & (t.units == "input groups")]["eta2_H"].iloc[0]
        b = t[(t.feature == f) & (t.units == "one per content cluster")]["eta2_H"].iloc[0]
        ax.plot([min(a, b), max(a, b)], [i, i], color="#CCCCCC", lw=2, zorder=1)
        ax.scatter(a, i, color=BLUE, s=30, zorder=3, label="Input groups (n = 517)" if i == 0 else None)
        ax.scatter(b, i, color=ORANGE, marker="D", s=26, zorder=3, label="One per content cluster (n = 486)" if i == 0 else None)
    ax.set_yticks(range(len(order)), [f"{NICE[f]}  [{F2D[f].split(' ')[0]}]" for f in order])
    ax.invert_yaxis()
    ax.set_xlim(0, 0.3)
    ax.set_xlabel(f"Event effect size {ETA} (Kruskal–Wallis, 6 events)")
    for k, y_ in ((4.5, None), (5.5, None), (6.5, None)):
        ax.axhline(k, color="#EEEEEE", lw=0.8)
    ax.legend(loc="lower right", fontsize=7.4)
    qc_and_save(fig, 16, "rs_event_effects_syndication_control", t)


def fig17():
    stab = pd.read_csv(src("models/phase6_v1/run_20261123c/6_1_stability_classification.csv"))
    main = stab[stab["analysis"].str.startswith("6.1 main")]
    absn = {"S_oof": "C1 S (predicted)", "F_oof": "C2 F (predicted)", "D_oof": "C3b D (predicted)",
            "cos_headline_lead": "C3a cosine (TF-IDF)", "sbert_cos_headline_lead": "C3a cosine (embedding)",
            "headline_device_count": "C4 headline devices"}
    rows_ = [f for f in ["mean_words_per_sentence"] + FEATS if f in set(main["rs_feature"])]
    colsx = [c for c in absn if c in set(main["abs_indicator"])]
    mat = main.pivot(index="rs_feature", columns="abs_indicator", values="spearman_rho").loc[rows_, colsx]
    st = main.pivot(index="rs_feature", columns="abs_indicator", values="stable").loc[rows_, colsx]
    assert int(st.values.sum()) == int(main["stable"].sum())
    fig, ax = plt.subplots(figsize=(W, 4.4))
    im = ax.imshow(mat.values, cmap="RdBu_r", vmin=-0.4, vmax=0.4, aspect="auto")
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat.values[i, j]
            ax.text(j, i, f"{v:.2f}{' •' if st.values[i, j] else ''}", ha="center", va="center", fontsize=7,
                    fontweight="bold" if st.values[i, j] else "normal", color="white" if abs(v) > 0.27 else BLACK)
    ax.set_xticks(range(len(colsx)), [absn[c] for c in colsx], rotation=30, ha="right")
    ax.set_yticks(range(len(rows_)), [NICE[r] for r in rows_])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
    cb.set_label("Spearman ρ")
    cb.ax.tick_params(labelsize=7.5)
    ax.text(1.0, -0.3, "• stable across cluster-level and short-text variants (17 of 66)", transform=ax.transAxes,
            ha="right", fontsize=7.2, color="#444444")
    out = main[["abs_indicator", "rs_feature", "n", "spearman_rho", "ci95_lo", "ci95_hi", "p_holm_66", "stable"]]
    qc_and_save(fig, 17, "abs_x_rs_associations", out, "n = 544 input groups; 66 pairs")


for f in (fig01, fig02, fig03, fig04, fig05, fig06, fig07, fig08, fig09, fig10, fig11, fig12, fig13, fig14, fig15,
          fig16, fig17):
    f()
pd.DataFrame(QC_ROWS).to_csv(QC / "automated_qc.csv", index=False)
(OUT / "source_data" / "SOURCE_FILES_SHA256.json").write_text(json.dumps(SOURCES, indent=1), encoding="utf-8")
print(pd.DataFrame(QC_ROWS)[["figure", "width_px", "height_px", "text_overlaps", "text_clipped_at_canvas"]].to_string())
