from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path.cwd()
PHASE3 = ROOT / "Phase3_Analysis"
TABLES = PHASE3 / "tables"
CHARTS = PHASE3 / "charts"

CHARTS.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 1. IMPROVED DOMAIN CHARTS WITH SAMPLE SIZE LABELS
# --------------------------------------------------

domain_file = TABLES / "domain_comparisons_minimum_n5.csv"
domains = pd.read_csv(domain_file)

constructs = {
    "final_S": "Sensationalism (S)",
    "final_F": "Framing Intensity (F)",
    "final_D": "Headline–Body Misalignment (D)"
}

for score, title in constructs.items():

    subset = domains[domains["score"] == score].copy()

    if subset.empty:
        print(f"WARNING: No domain data for {score}")
        continue

    subset = subset.sort_values(
        ["n_scored", "mean"],
        ascending=[True, True]
    ).tail(20)

    fig, ax = plt.subplots(figsize=(13, 9))

    bars = ax.barh(
        subset["domain"],
        subset["mean"]
    )

    for bar, (_, row) in zip(bars, subset.iterrows()):
        value = row["mean"]
        n = int(row["n_scored"])

        ax.text(
            value + 0.035,
            bar.get_y() + bar.get_height() / 2,
            f"n={n}",
            va="center",
            fontsize=9
        )

    ax.set_xlim(0, 4.45)
    ax.set_xlabel("Mean score (0–4)")
    ax.set_ylabel("Media domain")
    ax.set_title(
        f"{title} — Domain Comparison\n"
        "Top 20 by sample size; labels show article counts; descriptive only"
    )

    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)

    fig.tight_layout()

    output = CHARTS / f"{score}_domain_comparison_with_n.png"
    fig.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("Created:", output)

# --------------------------------------------------
# 2. ZOOMED D-BY-EVENT CHART
# --------------------------------------------------

event_file = TABLES / "event_score_comparisons_descriptive.csv"
event_data = pd.read_csv(event_file)

d = event_data[event_data["score"] == "final_D"].copy()
d = d.sort_values("event_id")

fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.bar(
    d["event_id"],
    d["mean"]
)

for bar, (_, row) in zip(bars, d.iterrows()):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.008,
        f"n={int(row['n_scored'])}",
        ha="center",
        va="bottom",
        fontsize=9
    )

upper = max(0.5, float(d["mean"].max()) + 0.12)
ax.set_ylim(0, upper)

ax.set_xlabel("Event ID")
ax.set_ylabel("Mean score (0–4)")
ax.set_title(
    "Headline–Body Misalignment (D) — Mean by Event\n"
    "Zoomed vertical axis; descriptive only"
)

ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)

fig.tight_layout()

output = CHARTS / "final_D_by_event_zoomed.png"
fig.savefig(output, dpi=300, bbox_inches="tight")
plt.close(fig)

print("Created:", output)

# --------------------------------------------------
# 3. CREATE REPRODUCIBLE REQUIREMENTS FILE
# --------------------------------------------------

requirements = """pandas==3.0.6
numpy==2.5.3
matplotlib==3.11.2
scipy==1.18.1
openpyxl==3.1.5
tabulate==0.10.0
"""

requirements_path = ROOT / "requirements.txt"

if requirements_path.exists():
    raise FileExistsError(
        "requirements.txt already exists. "
        "It was not overwritten."
    )

requirements_path.write_text(
    requirements,
    encoding="utf-8"
)

print("\nCreated:", requirements_path)

# --------------------------------------------------
# 4. FINAL INVENTORY
# --------------------------------------------------

print("\n========== NEW CHARTS ==========")

for path in sorted(CHARTS.glob("*with_n.png")):
    print(path.name, f"({path.stat().st_size:,} bytes)")

print("final_D_by_event_zoomed.png")

print("\n========== REQUIREMENTS ==========")
print(requirements_path.read_text(encoding="utf-8"))

print("\nFIGURE IMPROVEMENT COMPLETE")
