from pathlib import Path
import hashlib
import re
import sys

import pandas as pd

ROOT = Path.cwd()
PHASE2 = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
TEXT = ROOT / "data" / "processed" / "pilot_text_dataset_review_ready.csv"

ACCEPTED_STATUS = "USER_ACCEPTED_AI_ASSISTED_PROPOSAL; NOT INDEPENDENT HUMAN ANNOTATION"
EXPECTED_RECORDS = 328


def norm(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip().lower())


def url_key(value):
    return norm(value).rstrip("/")


def make_id(prefix, value):
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]
    return f"{prefix}_{digest}"


def distribution(series):
    counts = series.value_counts().sort_index()
    return {int(k): int(v) for k, v in counts.items()}


def report_conflicts(frame, key_col, score_col, label):
    conflicts = (
        frame.groupby(key_col)[score_col]
        .nunique()
        .loc[lambda x: x > 1]
        .index
        .tolist()
    )
    affected = frame[frame[key_col].isin(conflicts)]

    print(f"\n{label}")
    print(f"Conflicting groups: {len(conflicts)}")
    print(f"Records in conflicting groups: {len(affected)}")

    for key in conflicts:
        group = frame[frame[key_col] == key]
        print(
            f"  {key}: scores={sorted(group[score_col].dropna().unique().tolist())}; "
            f"records={group['record_id'].astype(str).tolist()}"
        )
    return set(conflicts)


def main():
    for path in (PHASE2, TEXT):
        if not path.exists():
            raise FileNotFoundError(f"Missing source file: {path}")

    phase2 = pd.read_csv(PHASE2, dtype={"record_id": str})
    text = pd.read_csv(TEXT, dtype={"url": str})

    required_phase2 = {
        "record_id", "event_id", "title", "domain", "url",
        "final_S", "final_F", "final_D", "decision_acceptance_status"
    }
    required_text = {"event_id", "title", "domain", "url", "text"}

    missing_p2 = required_phase2 - set(phase2.columns)
    missing_text = required_text - set(text.columns)
    if missing_p2 or missing_text:
        raise ValueError(
            f"Missing Phase 2 columns: {sorted(missing_p2)}\n"
            f"Missing text columns: {sorted(missing_text)}"
        )

    # Select accepted proposals with complete S/F/D triplets.
    accepted = phase2[
        phase2["decision_acceptance_status"].astype(str).str.strip()
        == ACCEPTED_STATUS
    ].copy()

    for col in ("final_S", "final_F", "final_D"):
        accepted[col] = pd.to_numeric(accepted[col], errors="coerce")

    accepted = accepted.dropna(subset=["final_S", "final_F", "final_D"]).copy()

    print("=" * 72)
    print("PHASE 4 — FULL-POOL F FEASIBILITY AUDIT (READ ONLY)")
    print("=" * 72)
    print(f"Accepted complete records: {len(accepted)}")
    print("Accepted records by event:")
    print(accepted["event_id"].value_counts().sort_index().to_string())

    if len(accepted) != EXPECTED_RECORDS:
        print(
            f"\nWARNING: expected {EXPECTED_RECORDS} accepted complete records, "
            f"but found {len(accepted)}. Check the acceptance filter before "
            "treating this audit as comparable to the previous diagnostic."
        )

    # Prepare URL keys and article text.
    accepted["_url_key"] = accepted["url"].map(url_key)
    text["_url_key"] = text["url"].map(url_key)

    if accepted["_url_key"].eq("").any() or text["_url_key"].eq("").any():
        raise ValueError("Blank URL found; refusing an ambiguous text match.")

    duplicate_text_urls = text["_url_key"].duplicated(keep=False)
    if duplicate_text_urls.any():
        examples = text.loc[duplicate_text_urls, "url"].head(10).tolist()
        raise ValueError(
            "Text dataset has duplicate normalized URLs. Resolve the join "
            f"ambiguity first. Examples: {examples}"
        )

    matched = accepted.merge(
        text[["_url_key", "text"]],
        on="_url_key",
        how="left",
        validate="many_to_one",
        indicator=True
    )

    unmatched = matched[matched["_merge"] != "both"]
    print(f"\nAccepted records without matched text: {len(unmatched)}")
    if len(unmatched):
        print(unmatched[["record_id", "event_id", "url"]].to_string(index=False))
        raise ValueError("Cannot continue: some accepted records lack matched text.")

    matched["body_norm"] = matched["text"].map(norm)
    matched["title_norm"] = matched["title"].map(norm)

    if matched["body_norm"].eq("").any():
        raise ValueError("Blank article body found; refusing to form content clusters.")
    if matched["title_norm"].eq("").any():
        raise ValueError("Blank title found; refusing to form input groups.")

    matched["content_cluster_id"] = matched["body_norm"].map(
        lambda x: make_id("C", x)
    )
    matched["input_group_id"] = (
        matched["title_norm"] + "\n" + matched["body_norm"]
    ).map(lambda x: make_id("I", x))

    print(f"Unique headline-body input groups: {matched['input_group_id'].nunique()}")
    print(f"Unique normalized body clusters: {matched['content_cluster_id'].nunique()}")

    # First exclusion level: conflicting F labels for identical title + body.
    input_conflicts = report_conflicts(
        matched, "input_group_id", "final_F",
        "STAGE 1 — HEADLINE-BODY INPUT CONFLICTS"
    )

    after_input = matched[
        ~matched["input_group_id"].isin(input_conflicts)
    ].copy()

    print("\nAfter excluding conflicting input groups:")
    print(f"Records remaining: {len(after_input)}")
    print(f"Input groups remaining: {after_input['input_group_id'].nunique()}")
    print(f"Body clusters remaining: {after_input['content_cluster_id'].nunique()}")

    # Second exclusion level: same body, potentially different headlines,
    # still carrying different F labels.
    body_conflicts = report_conflicts(
        after_input, "content_cluster_id", "final_F",
        "STAGE 2 — REMAINING BODY-CLUSTER CONFLICTS"
    )

    usable = after_input[
        ~after_input["content_cluster_id"].isin(body_conflicts)
    ].copy()

    # Each surviving input group has one F score.
    input_scores = usable.drop_duplicates("input_group_id")
    cluster_scores = usable.drop_duplicates("content_cluster_id")

    print("\n" + "=" * 72)
    print("FINAL CONSERVATIVE F FEASIBILITY COUNTS")
    print("=" * 72)
    print(f"Original accepted records: {len(matched)}")
    print(f"Input-conflict groups excluded: {len(input_conflicts)}")
    print(f"Records remaining after input exclusions: {len(after_input)}")
    print(f"Body-conflict clusters excluded: {len(body_conflicts)}")
    print(f"Records remaining after body exclusions: {len(usable)}")
    print(f"Usable headline-body input groups: {len(input_scores)}")
    print(f"Usable independent content clusters: {len(cluster_scores)}")

    print("\nF distribution by usable headline-body input groups:")
    print(distribution(input_scores["final_F"]))

    print("\nF distribution by usable independent content clusters:")
    print(distribution(cluster_scores["final_F"]))

    print("\nUsable independent content clusters by event:")
    print(
        cluster_scores.groupby("event_id")["content_cluster_id"]
        .nunique()
        .sort_index()
        .to_string()
    )

    print("\nEvent × F distribution by independent content clusters:")
    event_f = pd.crosstab(
        cluster_scores["event_id"],
        cluster_scores["final_F"]
    ).reindex(columns=[0, 1, 2, 3, 4], fill_value=0)
    print(event_f.to_string())

    print("\nRecord-level F distribution (for comparison only):")
    print(distribution(usable["final_F"]))

    print("\nAUDIT COMPLETE. No files were written or modified.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nAUDIT STOPPED: {exc}", file=sys.stderr)
        raise

