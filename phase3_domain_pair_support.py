from pathlib import Path
from itertools import combinations
import pandas as pd

ROOT = Path.cwd()
INPUT = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
OUT = ROOT / "Phase3_Analysis" / "tables"

events = ["E001", "E002", "E005", "E006", "E008", "E009"]
scores = ["final_S", "final_F", "final_D"]

df = pd.read_csv(INPUT, low_memory=False)

df = df[
    df["final_eligibility_decision"].isin(
        ["eligible", "eligible_with_quality_caveat"]
    )
    & df["event_id"].isin(events)
].copy()

for score in scores:
    df[score] = pd.to_numeric(df[score], errors="coerce")

# Summarise each domain-event combination.
cell = (
    df.groupby(["domain", "event_id"])
    .agg(
        articles=("record_id", "size"),
        **{
            f"{score}_median": (score, "median")
            for score in scores
        }
    )
    .reset_index()
)

# Only retain domain-event cells with at least 2 articles.
cell = cell[cell["articles"] >= 2].copy()

print("\n========== DOMAIN-LEVEL EVENT-PAIR SUPPORT ==========")

rows = []

for event_a, event_b in combinations(events, 2):
    a = cell[cell["event_id"] == event_a].set_index("domain")
    b = cell[cell["event_id"] == event_b].set_index("domain")

    common = a.index.intersection(b.index)

    row = {
        "event_a": event_a,
        "event_b": event_b,
        "shared_domains_with_n2_each": len(common)
    }

    for score in scores:
        col = f"{score}_median"

        valid = common[
            a.loc[common, col].notna()
            & b.loc[common, col].notna()
        ]

        differences = (
            a.loc[valid, col] - b.loc[valid, col]
        )

        row[f"{score}_domains"] = len(valid)
        row[f"{score}_median_within_domain_difference"] = (
            differences.median() if len(differences) else None
        )

    rows.append(row)

pairwise = pd.DataFrame(rows)

print(pairwise.to_string(index=False))

pairwise.to_csv(
    OUT / "domain_matched_event_pair_support.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSaved: domain_matched_event_pair_support.csv")

print("\n========== DOMAIN-EVENT CELL COVERAGE ==========")
print(
    cell.groupby("event_id")
    .agg(
        usable_domains=("domain", "nunique"),
        articles_in_usable_cells=("articles", "sum")
    )
    .to_string()
)

print("\n========== AUDIT COMPLETE ==========")
