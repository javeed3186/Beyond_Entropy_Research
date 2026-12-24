from pathlib import Path
from itertools import combinations

import pandas as pd
import numpy as np
from scipy.stats import kruskal, mannwhitneyu

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
OUT = ROOT / "Phase3_Analysis"
TABLES = OUT / "tables"

SCORES = ["final_S", "final_F", "final_D"]
MIN_EVENT_N = 20


def holm_adjust(p_values):
    """Holm-Bonferroni adjusted p-values."""
    p = np.asarray(p_values, dtype=float)
    m = len(p)
    order = np.argsort(p)
    adjusted = np.empty(m)
    running_max = 0.0

    for rank, idx in enumerate(order):
        value = min(1.0, (m - rank) * p[idx])
        running_max = max(running_max, value)
        adjusted[idx] = running_max

    return adjusted


def main():
    if not INPUT.exists():
        raise FileNotFoundError(INPUT)

    df = pd.read_csv(INPUT, low_memory=False)

    df = df[
        df["final_eligibility_decision"].isin(
            ["eligible", "eligible_with_quality_caveat"]
        )
    ].copy()

    for score in SCORES:
        df[score] = pd.to_numeric(df[score], errors="coerce")

    omnibus_rows = []
    pairwise_rows = []

    for score in SCORES:
        print(f"\n========== {score} ==========")

        valid = df[["event_id", score]].dropna()

        groups = {}
        for event, group in valid.groupby("event_id"):
            values = group[score].to_numpy()
            if len(values) >= MIN_EVENT_N:
                groups[event] = values

        print("Events included:", list(groups.keys()))
        print("Event sample sizes:", {k: len(v) for k, v in groups.items()})

        if len(groups) < 2:
            print("Not enough qualifying event groups.")
            continue

        H, p = kruskal(*groups.values())

        total_n = sum(len(v) for v in groups.values())
        k = len(groups)

        epsilon_sq = max(0, (H - k + 1) / (total_n - k))

        omnibus_rows.append({
            "score": score,
            "events_included": ";".join(groups.keys()),
            "number_of_events": k,
            "total_n": total_n,
            "kruskal_H": H,
            "p_value": p,
            "epsilon_squared": epsilon_sq,
        })

        print(f"Kruskal-Wallis H: {H:.4f}")
        print(f"Raw p-value: {p:.6f}")
        print(f"Epsilon squared: {epsilon_sq:.4f}")

        for event_a, event_b in combinations(groups.keys(), 2):
            a = groups[event_a]
            b = groups[event_b]

            result = mannwhitneyu(
                a, b, alternative="two-sided", method="asymptotic"
            )

            rank_biserial = (2 * result.statistic / (len(a) * len(b))) - 1

            pairwise_rows.append({
                "score": score,
                "event_a": event_a,
                "event_b": event_b,
                "n_a": len(a),
                "n_b": len(b),
                "median_a": np.median(a),
                "median_b": np.median(b),
                "mann_whitney_U": result.statistic,
                "raw_p_value": result.pvalue,
                "rank_biserial_effect": rank_biserial,
            })

    omnibus = pd.DataFrame(omnibus_rows)
    pairwise = pd.DataFrame(pairwise_rows)

    if not omnibus.empty:
        omnibus["holm_adjusted_p"] = holm_adjust(omnibus["p_value"].values)
        omnibus["adjusted_significant_0_05"] = (
            omnibus["holm_adjusted_p"] < 0.05
        )

        omnibus.to_csv(
            TABLES / "event_kruskal_wallis_tests.csv",
            index=False, encoding="utf-8-sig"
        )

    if not pairwise.empty:
        pairwise["holm_adjusted_p"] = holm_adjust(
            pairwise["raw_p_value"].values
        )
        pairwise["adjusted_significant_0_05"] = (
            pairwise["holm_adjusted_p"] < 0.05
        )

        pairwise.to_csv(
            TABLES / "event_pairwise_mann_whitney_tests.csv",
            index=False, encoding="utf-8-sig"
        )

    print("\n========== OMNIBUS TEST RESULTS ==========")
    if not omnibus.empty:
        print(omnibus.round(5).to_string(index=False))

    print("\n========== PAIRWISE RESULTS ==========")
    if not pairwise.empty:
        print(
            pairwise.sort_values(
                ["score", "holm_adjusted_p"]
            ).round(5).to_string(index=False)
        )

    print("\nFiles saved in:", TABLES.resolve())
    print("These are exploratory tests, not causal evidence.")


if __name__ == "__main__":
    main()
