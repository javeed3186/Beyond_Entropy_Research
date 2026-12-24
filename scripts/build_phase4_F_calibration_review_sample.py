from pathlib import Path
import hashlib
import random
import re
import sys

import pandas as pd

ROOT = Path.cwd()
PHASE2 = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
TEXT = ROOT / "data" / "processed" / "pilot_text_dataset_review_ready.csv"

ACCEPTED_STATUS = (
    "USER_ACCEPTED_AI_ASSISTED_PROPOSAL; "
    "NOT INDEPENDENT HUMAN ANNOTATION"
)
EXPECTED_RECORDS = 328
SEED = 20261119
PER_SCORE = 3
EXCERPT_CHARS = 650


def norm(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip().lower())


def make_id(prefix, value):
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]
    return f"{prefix}_{digest}"


def main():
    for path in (PHASE2, TEXT):
        if not path.exists():
            raise FileNotFoundError(f"Missing source file: {path}")

    phase2 = pd.read_csv(PHASE2, dtype={"record_id": str})
    text = pd.read_csv(TEXT, dtype={"url": str})

    accepted = phase2[
        phase2["decision_acceptance_status"].astype(str).str.strip()
        == ACCEPTED_STATUS
    ].copy()

    for col in ("final_S", "final_F", "final_D"):
        accepted[col] = pd.to_numeric(accepted[col], errors="coerce")

    accepted = accepted.dropna(
        subset=["final_S", "final_F", "final_D"]
    ).copy()

    if len(accepted) != EXPECTED_RECORDS:
        raise ValueError(
            f"Expected {EXPECTED_RECORDS} accepted complete records; "
            f"found {len(accepted)}. Stop and investigate."
        )

    accepted["_url_key"] = accepted["url"].map(
        lambda x: norm(x).rstrip("/")
    )
    text["_url_key"] = text["url"].map(
        lambda x: norm(x).rstrip("/")
    )

    if text["_url_key"].duplicated().any():
        raise ValueError("Duplicate normalized URLs in text dataset.")

    joined = accepted.merge(
        text[["_url_key", "text"]],
        on="_url_key",
        how="left",
        validate="many_to_one",
        indicator=True
    )

    if (joined["_merge"] != "both").any():
        raise ValueError("Some accepted records have no matched article text.")

    joined["body_norm"] = joined["text"].map(norm)
    joined["title_norm"] = joined["title"].map(norm)

    if joined["body_norm"].eq("").any():
        raise ValueError("Blank article body found.")
    if joined["title_norm"].eq("").any():
        raise ValueError("Blank article title found.")

    joined["content_cluster_id"] = joined["body_norm"].map(
        lambda x: make_id("C", x)
    )
    joined["input_group_id"] = (
        joined["title_norm"] + "\n" + joined["body_norm"]
    ).map(lambda x: make_id("I", x))

    # Exclude input groups with conflicting F labels.
    input_conflicts = (
        joined.groupby("input_group_id")["final_F"]
        .nunique()
    )
    input_conflicts = set(input_conflicts[input_conflicts > 1].index)

    after_input = joined[
        ~joined["input_group_id"].isin(input_conflicts)
    ].copy()

    # Exclude remaining body clusters with conflicting F labels.
    body_conflicts = (
        after_input.groupby("content_cluster_id")["final_F"]
        .nunique()
    )
    body_conflicts = set(body_conflicts[body_conflicts > 1].index)

    usable = after_input[
        ~after_input["content_cluster_id"].isin(body_conflicts)
    ].copy()

    # One row per independent content cluster for selection.
    clusters = (
        usable.sort_values(["event_id", "title", "record_id"])
        .groupby("content_cluster_id", as_index=False)
        .first()
    )

    clusters["final_F"] = clusters["final_F"].astype(int)
    clusters["body_length"] = clusters["body_norm"].str.len()

    if clusters["content_cluster_id"].nunique() != 108:
        raise ValueError(
            "Expected 108 usable clusters from the previous audit; "
            f"found {clusters['content_cluster_id'].nunique()}. "
            "Do not use this sample until the discrepancy is explained."
        )

    # Divide body lengths into three broad bands for sample diversity.
    q1 = clusters["body_length"].quantile(1 / 3)
    q2 = clusters["body_length"].quantile(2 / 3)

    def length_band(length):
        if length <= q1:
            return "shorter"
        if length <= q2:
            return "middle"
        return "longer"

    clusters["length_band"] = clusters["body_length"].map(length_band)

    rng = random.Random(SEED)
    selected = []
    event_counts = {}
    length_counts = {}

    # Select up to three clusters per score, balancing event and length.
    for score in range(5):
        candidates = clusters[clusters["final_F"] == score].copy()

        candidate_ids = candidates["content_cluster_id"].tolist()
        tie_order = candidate_ids[:]
        rng.shuffle(tie_order)
        tie_rank = {cid: i for i, cid in enumerate(tie_order)}

        candidates["_tie_rank"] = candidates["content_cluster_id"].map(
            tie_rank
        )

        candidates = candidates.sort_values(
            by=["event_id", "_tie_rank"]
        )

        chosen_for_score = []
        while len(chosen_for_score) < PER_SCORE and len(candidates):
            ranked = []
            for _, row in candidates.iterrows():
                event = str(row["event_id"])
                band = row["length_band"]
                ranked.append((
                    event_counts.get(event, 0),
                    length_counts.get(band, 0),
                    int(row["_tie_rank"]),
                    row["content_cluster_id"]
                ))

            ranked.sort()
            chosen_id = ranked[0][3]
            chosen_row = candidates[
                candidates["content_cluster_id"] == chosen_id
            ].iloc[0]

            chosen_for_score.append(chosen_row)
            selected.append(chosen_row)

            event = str(chosen_row["event_id"])
            band = chosen_row["length_band"]
            event_counts[event] = event_counts.get(event, 0) + 1
            length_counts[band] = length_counts.get(band, 0) + 1

            candidates = candidates[
                candidates["content_cluster_id"] != chosen_id
            ]

    sample_ids = [row["content_cluster_id"] for row in selected]
    selected_rows = usable[
        usable["content_cluster_id"].isin(sample_ids)
    ].copy()

    selected_rows = selected_rows.sort_values(
        ["final_F", "event_id", "record_id"]
    )

    print("=" * 78)
    print("PHASE 4 — F CALIBRATION REVIEW SAMPLE")
    print("=" * 78)
    print("READ ONLY — no files written or modified")
    print(f"Seed: {SEED}")
    print(f"Accepted complete records: {len(accepted)}")
    print(f"Excluded conflicting input groups: {len(input_conflicts)}")
    print(f"Excluded conflicting body clusters: {len(body_conflicts)}")
    print(f"Usable independent clusters: {len(clusters)}")
    print(f"Selected independent clusters: {len(selected)}")
    print(f"Selected cluster distribution: "
          f"{pd.Series([int(x['final_F']) for x in selected]).value_counts().sort_index().to_dict()}")

    print("\nSELECTED SAMPLE")
    print("-" * 78)

    for number, row in enumerate(selected, start=1):
        cid = row["content_cluster_id"]
        score = int(row["final_F"])
        cluster_rows = selected_rows[
            selected_rows["content_cluster_id"] == cid
        ]

        titles = sorted(cluster_rows["title"].dropna().astype(str).unique())
        record_ids = sorted(
            cluster_rows["record_id"].dropna().astype(str).unique()
        )

        body = str(row["text"])
        excerpt = re.sub(r"\s+", " ", body).strip()[:EXCERPT_CHARS]
        if len(body) > EXCERPT_CHARS:
            excerpt += " [...]"

        print(f"\nSAMPLE {number:02d} | F={score}")
        print(f"Cluster: {cid}")
        print(f"Event: {row['event_id']}")
        print(f"Body length: {int(row['body_length'])} characters")
        print(f"Length band: {row['length_band']}")
        print(f"Records in cluster: {len(record_ids)}")
        print(f"Record IDs: {', '.join(record_ids)}")
        print("Headline(s):")
        for title in titles:
            print(f"  - {title}")
        print(f"Body excerpt: {excerpt}")

    print("\n" + "=" * 78)
    print("SAMPLE EVENT DISTRIBUTION")
    print(
        pd.Series([str(x["event_id"]) for x in selected])
        .value_counts().sort_index().to_string()
    )

    print("\nSAMPLE LENGTH-BAND DISTRIBUTION")
    print(
        pd.Series([x["length_band"] for x in selected])
        .value_counts().to_string()
    )

    print("\nEND — inspect this sample before making any codebook changes.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nSAMPLE GENERATION STOPPED: {exc}", file=sys.stderr)
        raise
