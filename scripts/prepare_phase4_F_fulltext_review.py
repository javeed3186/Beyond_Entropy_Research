from pathlib import Path
import hashlib
import random
import re
import sys
import pandas as pd

ROOT = Path.cwd()
P2 = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
TP = ROOT / "data" / "processed" / "pilot_text_dataset_review_ready.csv"
OUT = ROOT / "data" / "processed" / "phase4_reconciliation" / "phase4_F_calibration_review_sample_fulltext.csv"

STATUS = "USER_ACCEPTED_AI_ASSISTED_PROPOSAL; NOT INDEPENDENT HUMAN ANNOTATION"
SEED = 20261119
EXPECTED_CLUSTERS = 108

def norm(x):
    if pd.isna(x):
        return ""
    return re.sub(r"\s+", " ", str(x).strip().lower())

def make_id(prefix, value):
    return prefix + "_" + hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]

def main():
    if OUT.exists():
        raise FileExistsError(f"Refusing to overwrite: {OUT}")

    p2 = pd.read_csv(P2, dtype={"record_id": str})
    tx = pd.read_csv(TP, dtype={"url": str})

    a = p2[
        p2["decision_acceptance_status"].astype(str).str.strip() == STATUS
    ].copy()

    for c in ["final_S", "final_F", "final_D"]:
        a[c] = pd.to_numeric(a[c], errors="coerce")

    a = a.dropna(subset=["final_S", "final_F", "final_D"]).copy()
    if len(a) != 328:
        raise ValueError(f"Expected 328 accepted complete records; found {len(a)}")

    a["_url"] = a["url"].map(lambda x: norm(x).rstrip("/"))
    tx["_url"] = tx["url"].map(lambda x: norm(x).rstrip("/"))

    if tx["_url"].duplicated().any():
        raise ValueError("Duplicate normalized URLs in text dataset.")

    j = a.merge(
        tx[["_url", "text", "text_length", "language"]],
        on="_url", how="left", validate="many_to_one", indicator=True
    )

    if (j["_merge"] != "both").any():
        raise ValueError("Some accepted records have no matched text.")

    j["body_norm"] = j["text"].map(norm)
    j["title_norm"] = j["title"].map(norm)

    j["content_cluster_id"] = j["body_norm"].map(
        lambda x: make_id("C", x)
    )
    j["input_group_id"] = (
        j["title_norm"] + "\n" + j["body_norm"]
    ).map(lambda x: make_id("I", x))

    input_conflicts = set(
        j.groupby("input_group_id")["final_F"].nunique()
        .loc[lambda s: s > 1].index
    )
    remaining = j[~j["input_group_id"].isin(input_conflicts)].copy()

    body_conflicts = set(
        remaining.groupby("content_cluster_id")["final_F"].nunique()
        .loc[lambda s: s > 1].index
    )
    usable = remaining[
        ~remaining["content_cluster_id"].isin(body_conflicts)
    ].copy()

    representatives = (
        usable.sort_values(["event_id", "title", "record_id"])
        .groupby("content_cluster_id", as_index=False)
        .first()
    )
    representatives["final_F"] = representatives["final_F"].astype(int)
    representatives["body_length"] = representatives["body_norm"].str.len()

    if representatives["content_cluster_id"].nunique() != EXPECTED_CLUSTERS:
        raise ValueError(
            f"Expected {EXPECTED_CLUSTERS} usable clusters; "
            f"found {representatives['content_cluster_id'].nunique()}"
        )

    q1 = representatives["body_length"].quantile(1/3)
    q2 = representatives["body_length"].quantile(2/3)

    def band(n):
        return "shorter" if n <= q1 else ("middle" if n <= q2 else "longer")

    representatives["length_band"] = representatives["body_length"].map(band)

    rng = random.Random(SEED)
    event_counts, length_counts = {}, {}
    selected = []

    for score in range(5):
        candidates = representatives[
            representatives["final_F"] == score
        ].copy()

        ids = candidates["content_cluster_id"].tolist()
        shuffled = ids[:]
        rng.shuffle(shuffled)
        rank = {cid: i for i, cid in enumerate(shuffled)}
        candidates["_rank"] = candidates["content_cluster_id"].map(rank)

        while len([x for x in selected if int(x["final_F"]) == score]) < 3 and len(candidates):
            ranked = []
            for _, r in candidates.iterrows():
                ev = str(r["event_id"])
                lb = r["length_band"]
                ranked.append((
                    event_counts.get(ev, 0),
                    length_counts.get(lb, 0),
                    int(r["_rank"]),
                    r["content_cluster_id"]
                ))

            ranked.sort()
            chosen_id = ranked[0][3]
            chosen = candidates[
                candidates["content_cluster_id"] == chosen_id
            ].iloc[0]

            selected.append(chosen)
            ev, lb = str(chosen["event_id"]), chosen["length_band"]
            event_counts[ev] = event_counts.get(ev, 0) + 1
            length_counts[lb] = length_counts.get(lb, 0) + 1
            candidates = candidates[
                candidates["content_cluster_id"] != chosen_id
            ]

    selected_ids = [r["content_cluster_id"] for r in selected]
    sample = usable[usable["content_cluster_id"].isin(selected_ids)].copy()

    rows = []
    for number, r in enumerate(selected, 1):
        group = sample[
            sample["content_cluster_id"] == r["content_cluster_id"]
        ]
        record_ids = sorted(group["record_id"].astype(str).unique())
        titles = sorted(group["title"].astype(str).unique())

        rows.append({
            "sample_number": number,
            "content_cluster_id": r["content_cluster_id"],
            "input_group_ids": " | ".join(sorted(group["input_group_id"].unique())),
            "record_ids": " | ".join(record_ids),
            "event_id": r["event_id"],
            "existing_final_F": int(r["final_F"]),
            "final_S_context_only": r["final_S"],
            "final_D_context_only": r["final_D"],
            "headline_variants": " || ".join(titles),
            "domain": r["domain"],
            "publication_date": r.get("date", ""),
            "language": r.get("language", ""),
            "body_length_characters": len(str(r["text"])),
            "body_text": r["text"],
            "reviewer_proposed_F": "",
            "reviewer_reasoning": "",
            "competing_perspectives": "",
            "headline_body_relationship": "",
            "review_status": "NOT YET REVIEWED"
        })

    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False, encoding="utf-8-sig")

    check = pd.read_csv(OUT)
    if len(check) != 14 or check["content_cluster_id"].nunique() != 14:
        raise AssertionError("Post-write verification failed.")

    print("EXPORT COMPLETE")
    print(f"File: {OUT}")
    print(f"Independent articles: {len(check)}")
    print("F distribution:")
    print(check["existing_final_F"].value_counts().sort_index().to_dict())
    print(f"Full text populated: {int(check['body_text'].notna().sum())}/14")
    print("Original Phase 2 and text datasets were not modified.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"STOPPED: {e}", file=sys.stderr)
        raise
