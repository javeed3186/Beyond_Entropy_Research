from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
OUT = ROOT / "Phase3_Analysis" / "tables"

df = pd.read_csv(INPUT, low_memory=False)

df = df[
    df["final_eligibility_decision"].isin(
        ["eligible", "eligible_with_quality_caveat"]
    )
].copy()

events = ["E001", "E002", "E005", "E006", "E008", "E009"]
df = df[df["event_id"].isin(events)].copy()

scores = ["final_S", "final_F", "final_D"]

for col in scores:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Identify domains appearing in at least two selected events.
domain_event = pd.crosstab(df["domain"], df["event_id"])
shared_domains = domain_event[
    (domain_event > 0).sum(axis=1) >= 2
].index

shared = df[df["domain"].isin(shared_domains)].copy()

print("\n========== SHARED-SOURCE SENSITIVITY AUDIT ==========")
print("Selected events:", events)
print("All articles in selected events:", len(df))
print("Shared domains:", len(shared_domains))
print("Articles from shared domains:", len(shared))

# Keep only domain-event cells with at least 2 articles.
cell_counts = (
    shared.groupby(["domain", "event_id"])
    .size()
    .rename("cell_n")
    .reset_index()
)

usable_cells = cell_counts[cell_counts["cell_n"] >= 2]
usable = shared.merge(
    usable_cells[["domain", "event_id"]],
    on=["domain", "event_id"],
    how="inner"
)

print("\nArticles in event-domain cells with n >= 2:", len(usable))
print("Domains represented in usable cells:", usable["domain"].nunique())
print("Events represented:", sorted(usable["event_id"].unique()))

print("\n========== EVENT COVERAGE ==========")
print(
    usable.groupby("event_id").agg(
        articles=("record_id", "size"),
        domains=("domain", "nunique")
    ).to_string()
)

print("\n========== WITHIN-DOMAIN SCORE SUMMARY ==========")

rows = []

for (domain, event), group in usable.groupby(["domain", "event_id"]):
    row = {
        "domain": domain,
        "event_id": event,
        "n": len(group)
    }

    for score in scores:
        vals = group[score].dropna()
        row[f"{score}_n"] = len(vals)
        row[f"{score}_mean"] = vals.mean()
        row[f"{score}_median"] = vals.median()

    rows.append(row)

summary = pd.DataFrame(rows)
summary.to_csv(
    OUT / "shared_domain_event_sensitivity.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSaved: shared_domain_event_sensitivity.csv")
print("\nTop repeated domains:")
print(
    usable.groupby("domain").size()
    .sort_values(ascending=False)
    .head(20).to_string()
)

print("\n========== AUDIT COMPLETE ==========")
