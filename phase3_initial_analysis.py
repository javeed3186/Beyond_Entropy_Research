import warnings
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
OUT = ROOT / "Phase3_Analysis"
CHARTS = OUT / "charts"
TABLES = OUT / "tables"

SCORES = ["final_S", "final_F", "final_D"]
LABELS = {
    "final_S": "Sensationalism (S)",
    "final_F": "Framing Intensity (F)",
    "final_D": "Headline-Body Misalignment (D)",
}
MIN_DOMAIN_N = 5


def main():
    if not INPUT.exists():
        raise FileNotFoundError(f"Dataset not found: {INPUT}")

    CHARTS.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(INPUT, low_memory=False)

    required = [
        "record_id", "event_id", "domain", *SCORES,
        "final_eligibility_decision", "final_scoring_disposition"
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    for col in SCORES:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        invalid = df[col].notna() & ~df[col].between(0, 4)
        if invalid.any():
            raise ValueError(f"{col} has scores outside 0-4.")

    included = df[
        df["final_eligibility_decision"].isin(
            ["eligible", "eligible_with_quality_caveat"]
        )
    ].copy()

    observed = {
        "original": len(df),
        "included": len(included),
        "excluded": int((df["final_eligibility_decision"] == "excluded").sum()),
        "complete_triplets": int(included[SCORES].notna().all(axis=1).sum()),
        "any_score": int(included[SCORES].notna().any(axis=1).sum()),
    }
    expected = {
        "original": 759,
        "included": 733,
        "excluded": 26,
        "complete_triplets": 732,
        "any_score": 733,
    }
    if observed != expected:
        raise ValueError(
            f"Population check failed. Observed: {observed}; expected: {expected}"
        )

    # Missing-score audit
    missing_audit = included.loc[
        included[SCORES].isna().any(axis=1),
        [
            "record_id", "event_id", "domain", *SCORES,
            "final_eligibility_decision", "final_scoring_disposition",
            "final_score_triplet_status"
        ]
    ]
    missing_audit.to_csv(
        TABLES / "missing_score_audit_included.csv",
        index=False, encoding="utf-8-sig"
    )

    # S/F/D frequency tables, descriptive statistics and charts
    descriptive_rows = []
    frequency_tables = {}

    for score in SCORES:
        values = included[score].dropna()

        descriptive_rows.append({
            "score": score,
            "construct": LABELS[score],
            "n": len(values),
            "mean": values.mean(),
            "sd": values.std(ddof=1),
            "median": values.median(),
            "q1": values.quantile(0.25),
            "q3": values.quantile(0.75),
            "iqr": values.quantile(0.75) - values.quantile(0.25),
            "minimum": values.min(),
            "maximum": values.max(),
            "missing_among_included": included[score].isna().sum(),
        })

        counts = values.value_counts().reindex(range(5), fill_value=0)

        freq = pd.DataFrame({
            "score_value": range(5),
            "count": counts.values,
            "percentage": counts.values / len(values) * 100,
        })
        freq["score"] = score
        freq["construct"] = LABELS[score]

        frequency_tables[score] = freq
        freq.to_csv(
            TABLES / f"{score}_frequency.csv",
            index=False, encoding="utf-8-sig"
        )

        fig, ax = plt.subplots(figsize=(8, 5))
        bars = ax.bar(freq["score_value"].astype(str), freq["count"])
        ax.set_title(f"{LABELS[score]} - Score Distribution")
        ax.set_xlabel("Score (0-4)")
        ax.set_ylabel("Number of articles")
        ax.set_xticks(range(5), [str(i) for i in range(5)])
        ax.grid(axis="y", alpha=0.25)

        for bar, count, pct in zip(
            bars, freq["count"], freq["percentage"]
        ):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                f"{count}\n({pct:.1f}%)",
                ha="center", va="bottom", fontsize=9
            )

        fig.tight_layout()
        fig.savefig(CHARTS / f"{score}_distribution.png", dpi=200)
        plt.close(fig)

    descriptive = pd.DataFrame(descriptive_rows).set_index("score")
    descriptive.to_csv(
        TABLES / "S_F_D_descriptive_statistics.csv",
        encoding="utf-8-sig"
    )

    # Event comparisons
    event_rows = []

    for event, group in included.groupby("event_id", dropna=False):
        for score in SCORES:
            values = group[score].dropna()

            event_rows.append({
                "event_id": event,
                "score": score,
                "construct": LABELS[score],
                "records_in_event": len(group),
                "n_scored": len(values),
                "mean": values.mean(),
                "median": values.median(),
                "sd": values.std(ddof=1) if len(values) > 1 else np.nan,
                "small_group_flag_n_lt_20": len(values) < 20,
            })

    event_summary = pd.DataFrame(event_rows)
    event_summary.to_csv(
        TABLES / "event_score_comparisons_descriptive.csv",
        index=False, encoding="utf-8-sig"
    )

    for score in SCORES:
        plot = event_summary[
            event_summary["score"] == score
        ].sort_values("event_id")

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.bar(plot["event_id"].astype(str), plot["mean"])
        ax.set_title(f"{LABELS[score]} - Mean by Event (Descriptive)")
        ax.set_xlabel("Event ID")
        ax.set_ylabel("Mean score (0-4)")
        ax.set_ylim(0, 4)
        ax.grid(axis="y", alpha=0.25)

        for i, row in enumerate(plot.itertuples()):
            if pd.notna(row.mean):
                ax.text(i, row.mean + 0.06, f"n={row.n_scored}",
                        ha="center", fontsize=8)

        fig.tight_layout()
        fig.savefig(CHARTS / f"{score}_by_event.png", dpi=200)
        plt.close(fig)

    # Exploratory domain comparisons: minimum 5 scored records per domain
    domain_rows = []
    coverage_rows = []

    for score in SCORES:
        valid = included[included[score].notna()]

        stats = valid.groupby("domain")[score].agg(
            n_scored="count",
            mean="mean",
            median="median",
            sd="std"
        )

        selected = stats[stats["n_scored"] >= MIN_DOMAIN_N].copy()
        selected["score"] = score
        selected["construct"] = LABELS[score]
        selected["minimum_domain_n"] = MIN_DOMAIN_N
        selected["interpretation_note"] = (
            "Exploratory descriptive comparison; not a source ranking."
        )

        domain_rows.append(selected.reset_index())

        coverage_rows.append({
            "score": score,
            "construct": LABELS[score],
            "total_scored_articles": len(valid),
            "unique_domains_with_scores": valid["domain"].nunique(),
            "domains_meeting_minimum_n": len(selected),
            "articles_in_domains_meeting_minimum_n":
                int(valid["domain"].isin(selected.index).sum()),
            "minimum_domain_n": MIN_DOMAIN_N,
        })

        top = selected.sort_values(
            "n_scored", ascending=False
        ).head(20).sort_values("mean")

        if not top.empty:
            fig, ax = plt.subplots(
                figsize=(11, max(5, len(top) * 0.35))
            )
            ax.barh(top.index.astype(str), top["mean"])
            ax.set_title(
                f"{LABELS[score]} - Domains with at least "
                f"{MIN_DOMAIN_N} articles\nTop 20 by sample size; descriptive only"
            )
            ax.set_xlabel("Mean score (0-4)")
            ax.set_ylabel("Domain")
            ax.set_xlim(0, 4)
            ax.grid(axis="x", alpha=0.25)
            fig.tight_layout()
            fig.savefig(
                CHARTS / f"{score}_domain_comparison_top20.png",
                dpi=200
            )
            plt.close(fig)

    domain_summary = pd.concat(domain_rows, ignore_index=True)
    domain_summary.to_csv(
        TABLES / "domain_comparisons_minimum_n5.csv",
        index=False, encoding="utf-8-sig"
    )

    domain_coverage = pd.DataFrame(coverage_rows)
    domain_coverage.to_csv(
        TABLES / "domain_comparison_coverage.csv",
        index=False, encoding="utf-8-sig"
    )

    # Event and domain sample-size tables
    event_sizes = included.groupby("event_id", dropna=False).agg(
        included_records=("record_id", "size"),
        S_n=("final_S", "count"),
        F_n=("final_F", "count"),
        D_n=("final_D", "count"),
    )
    event_sizes.to_csv(
        TABLES / "event_sample_sizes.csv",
        encoding="utf-8-sig"
    )

    domain_sizes = included.groupby("domain", dropna=False).agg(
        included_records=("record_id", "size"),
        S_n=("final_S", "count"),
        F_n=("final_F", "count"),
        D_n=("final_D", "count"),
    ).sort_values("included_records", ascending=False)

    domain_sizes.to_csv(
        TABLES / "domain_sample_sizes_all.csv",
        encoding="utf-8-sig"
    )

    # Excel workbook
    workbook = OUT / "Beyond_Entropy_Phase3_Analysis_Tables.xlsx"

    with pd.ExcelWriter(workbook, engine="openpyxl") as writer:
        descriptive.to_excel(writer, sheet_name="Descriptive_Stats")

        for score, freq in frequency_tables.items():
            freq.to_excel(
                writer, sheet_name=f"{score}_Frequency", index=False
            )

        event_summary.to_excel(
            writer, sheet_name="Event_Comparisons", index=False
        )
        domain_summary.to_excel(
            writer, sheet_name="Domain_Comparisons", index=False
        )
        domain_coverage.to_excel(
            writer, sheet_name="Domain_Coverage", index=False
        )
        event_sizes.to_excel(writer, sheet_name="Event_Sample_Sizes")
        domain_sizes.to_excel(writer, sheet_name="All_Domain_Sizes")
        missing_audit.to_excel(
            writer, sheet_name="Missing_Score_Audit", index=False
        )

    # Methods note
    methods = f"""# Phase 3 - Initial Descriptive Analysis

## Input and population
Input: `{INPUT.name}`. The original Phase 2 CSV is read-only.
Original records: {len(df)}
Included eligible records: {len(included)}
Excluded records: {observed['excluded']}
Complete S/F/D triplets: {observed['complete_triplets']}

## Score-specific sample sizes
S: {included['final_S'].count()}
F: {included['final_F'].count()}
D: {included['final_D'].count()}

## Analysis rules
- Uses final_S, final_F and final_D.
- Includes eligible and eligible_with_quality_caveat records.
- Excludes records marked excluded.
- Missing scores are not imputed; record 707 retains missing D.
- Scores are ordinal values from 0 to 4.
- Event comparisons are descriptive; groups below n=20 are flagged.
- Domain comparisons require at least {MIN_DOMAIN_N} scored records per domain.
- Domain comparisons are exploratory, not source rankings.
- No inferential tests or causal claims are made in this initial analysis.
- Scores are AI-assisted decisions authorized by the researcher, not independent human annotations or validated gold-standard labels.

## Outputs
- tables/: frequency, descriptive, event, domain, sample-size and missingness tables.
- charts/: score distributions and descriptive event/domain comparisons.
- {workbook.name}: combined Excel tables.

## Limitations
Event differences may reflect event composition. Domain comparisons are limited by small and unequal source sample sizes. Quality-caveat records remain included and should be examined in sensitivity analysis before strong conclusions are drawn.
"""

    (OUT / "PHASE3_METHODS_AND_OUTPUTS.md").write_text(
        methods, encoding="utf-8"
    )

    print("\n========== PHASE 3 INITIAL ANALYSIS COMPLETE ==========")
    print("Verified population:", observed)
    print("\nDescriptive statistics:")
    print(descriptive.round(3).to_string())
    print("\nDomain comparison coverage:")
    print(domain_coverage.to_string(index=False))
    print("\nOutput folder:", OUT.resolve())
    print("Excel workbook:", workbook.resolve())
    print("Original Phase 2 dataset was not modified.")


if __name__ == "__main__":
    main()
