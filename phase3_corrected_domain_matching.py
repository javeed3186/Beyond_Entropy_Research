from pathlib import Path
from itertools import combinations
import pandas as pd

ROOT = Path(__file__).resolve().parent

INPUT = (
    ROOT / "Phase2_Final" /
    "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
)

OUT = ROOT / "Phase3_Analysis" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

EVENTS = ["E001", "E002", "E005", "E006", "E008", "E009"]

SCORES = {
    "final_S": "Sensationalism",
    "final_F": "Framing Intensity",
    "final_D": "Headline-Body Misalignment"
}

MIN_VALID_N = 2

df = pd.read_csv(INPUT, low_memory=False)

df = df[
    df["final_eligibility_decision"].isin(
        ["eligible", "eligible_with_quality_caveat"]
    )
    & df["event_id"].isin(EVENTS)
].copy()

for score in SCORES:
    df[score] = pd.to_numeric(df[score], errors="coerce")

print("\n========== CORRECTED DOMAIN MATCHING AUDIT ==========")
print("Selected events:", EVENTS)
print("Included articles:", len(df))
print("Minimum valid observations per cell:", MIN_VALID_N)

# Build score-specific domain-event summaries.
summaries = {}

for score, construct in SCORES.items():

    summary = (
        df.groupby(["domain", "event_id"])
        .agg(
            valid_n=(score, "count"),
            median=(score, "median"),
            mean=(score, "mean")
        )
        .reset_index()
    )

    summary["construct"] = construct
    summaries[score] = summary

    print(f"\n{construct}")
    print(
        "Usable domain-event cells:",
        int((summary["valid_n"] >= MIN_VALID_N).sum())
    )

    summary.to_csv(
        OUT / f"{score}_domain_event_valid_counts.csv",
        index=False,
        encoding="utf-8-sig"
    )

# Match domains separately for every construct and event pair.
results = []

for score, construct in SCORES.items():

    summary = summaries[score]

    for event_a, event_b in combinations(EVENTS, 2):

        a = summary[
            (summary["event_id"] == event_a)
            & (summary["valid_n"] >= MIN_VALID_N)
        ].set_index("domain")

        b = summary[
            (summary["event_id"] == event_b)
            & (summary["valid_n"] >= MIN_VALID_N)
        ].set_index("domain")

        common = a.index.intersection(b.index)

        differences = (
            a.loc[common, "median"]
            - b.loc[common, "median"]
        )

        results.append({
            "construct": construct,
            "score_column": score,
            "event_a": event_a,
            "event_b": event_b,
            "matched_domains": len(common),
            "event_a_valid_articles": int(
                a.loc[common, "valid_n"].sum()
            ),
            "event_b_valid_articles": int(
                b.loc[common, "valid_n"].sum()
            ),
            "median_within_domain_difference": (
                differences.median()
                if len(differences) else None
            ),
            "domains_event_a_higher": int(
                (differences > 0).sum()
            ),
            "domains_event_b_higher": int(
                (differences < 0).sum()
            ),
            "domains_tied": int(
                (differences == 0).sum()
            )
        })

result_df = pd.DataFrame(results)

output = OUT / "corrected_domain_matched_event_comparisons.csv"

result_df.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

print("\n========== MATCHED EVENT COMPARISONS ==========")

for construct in SCORES.values():
    print(f"\n--- {construct} ---")

    subset = result_df[
        result_df["construct"] == construct
    ]

    print(
        subset[
            [
                "event_a",
                "event_b",
                "matched_domains",
                "median_within_domain_difference",
                "domains_event_a_higher",
                "domains_event_b_higher",
                "domains_tied"
            ]
        ].to_string(index=False)
    )

print("\nSaved:", output)
print("\n========== AUDIT COMPLETE ==========")
