from pathlib import Path
import pandas as pd
import re
import hashlib

ROOT = Path.cwd()
MASTER = ROOT / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
TEXT = ROOT / "data/processed/pilot_text_dataset_review_ready.csv"

ACCEPTED_STATUS = (
    "USER_ACCEPTED_AI_ASSISTED_PROPOSAL; NOT INDEPENDENT HUMAN ANNOTATION"
)

def normalize_url(value):
    value = str(value).strip().lower()
    value = re.sub(r"^https?://", "", value)
    value = re.sub(r"^www\.", "", value)
    return value.rstrip("/")

def normalize_text(value):
    value = str(value or "").lower()
    return re.sub(r"\s+", " ", value).strip()

def make_id(prefix, value):
    return prefix + hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]

def word_set(value):
    return set(re.findall(r"[a-z]{3,}", str(value).lower()))

def cosine_similarity(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / ((len(a) * len(b)) ** 0.5)

def split_paragraphs(text):
    # Handle both blank-line and single-line paragraph separators.
    parts = re.split(r"\n+|\r+", str(text))
    return [p.strip() for p in parts if len(p.strip()) >= 80]

def inspect_text(text):
    text = str(text or "").strip()
    flags = []
    paragraphs = split_paragraphs(text)

    if len(text) < 500:
        flags.append("VERY_SHORT_TEXT")
    if len(text) > 15000:
        flags.append("VERY_LONG_TEXT")
    if len(paragraphs) >= 12:
        flags.append("MANY_PARAGRAPHS")

    transitions = []
    for i in range(len(paragraphs) - 1):
        a = word_set(paragraphs[i])
        b = word_set(paragraphs[i + 1])

        if len(a) >= 8 and len(b) >= 8:
            similarity = cosine_similarity(a, b)
            if similarity < 0.035:
                transitions.append({
                    "after_paragraph": i + 1,
                    "similarity": round(similarity, 4)
                })

    if len(transitions) >= 3:
        flags.append("MULTIPLE_LOW_SIMILARITY_TRANSITIONS")

    boilerplate_patterns = [
        r"\brelated articles\b",
        r"\bread more:\b",
        r"\bsubscribe to our newsletter\b",
        r"\bdownload our app\b",
        r"\bmore stories\b",
        r"\bclick here\b",
        r"\bshare this article\b",
        r"\bprivacy policy\b",
        r"\bterms of use\b",
    ]

    boilerplate_hits = sum(
        len(re.findall(pattern, text, flags=re.IGNORECASE))
        for pattern in boilerplate_patterns
    )

    if boilerplate_hits >= 2:
        flags.append("POSSIBLE_PAGE_BOILERPLATE")

    headline_like = 0
    for paragraph in paragraphs:
        if len(paragraph) < 180 and (
            paragraph.isupper()
            or (
                paragraph.count(":") >= 1
                and len(paragraph.split()) <= 18
            )
        ):
            headline_like += 1

    if headline_like >= 3:
        flags.append("MULTIPLE_HEADLINE_LIKE_BLOCKS")

    return flags, len(text), len(paragraphs), transitions

def main():
    master = pd.read_csv(MASTER, dtype=str).fillna("")
    text_df = pd.read_csv(TEXT, dtype=str).fillna("")

    accepted = master[
        (master["decision_acceptance_status"] == ACCEPTED_STATUS)
        & master["final_S"].str.strip().ne("")
        & master["final_F"].str.strip().ne("")
        & master["final_D"].str.strip().ne("")
    ].copy()

    accepted["_url_key"] = accepted["url"].map(normalize_url)
    text_df["_url_key"] = text_df["url"].map(normalize_url)

    if accepted["_url_key"].duplicated().any():
        raise ValueError("Duplicate URLs in accepted master records.")
    if text_df["_url_key"].duplicated().any():
        raise ValueError("Duplicate URLs in text dataset.")

    text_lookup = text_df.set_index("_url_key")["text"].to_dict()
    accepted["text"] = accepted["_url_key"].map(text_lookup)

    if accepted["text"].isna().any():
        raise ValueError("Some accepted records have no matching text.")

    accepted["text"] = accepted["text"].fillna("")
    accepted["_body"] = accepted["text"].map(normalize_text)
    accepted["_title"] = accepted["title"].map(normalize_text)

    if accepted["_body"].eq("").any():
        raise ValueError("Blank article text found.")

    accepted["_input_key"] = accepted.apply(
        lambda r: make_id("I_", r["_title"] + "\n" + r["_body"]),
        axis=1
    )
    accepted["_cluster_key"] = accepted["_body"].map(
        lambda x: make_id("C_", x)
    )

    input_conflicts = (
        accepted.groupby("_input_key")["final_F"].nunique()
    )
    conflicting_inputs = set(input_conflicts[input_conflicts > 1].index)

    after_input = accepted[
        ~accepted["_input_key"].isin(conflicting_inputs)
    ].copy()

    cluster_conflicts = (
        after_input.groupby("_cluster_key")["final_F"].nunique()
    )
    conflicting_clusters = set(
        cluster_conflicts[cluster_conflicts > 1].index
    )

    pool = after_input[
        ~after_input["_cluster_key"].isin(conflicting_clusters)
    ].copy()

    # Mandatory reconstruction checks.
    checks = {
        "328 accepted complete records": len(accepted) == 328,
        "6 conflicting input groups": len(conflicting_inputs) == 6,
        "190 records after input exclusions": len(after_input) == 190,
        "1 remaining conflicting body cluster": len(conflicting_clusters) == 1,
        "16 records in remaining conflicting cluster":
            len(after_input) - len(pool) == 16,
        "174 final records": len(pool) == 174,
        "121 headline-body inputs": pool["_input_key"].nunique() == 121,
        "108 independent content clusters":
            pool["_cluster_key"].nunique() == 108,
    }

    print("\n========== RECONSTRUCTION CHECKS ==========")
    for name, passed in checks.items():
        print(("PASS" if passed else "FAIL") + ": " + name)

    if not all(checks.values()):
        raise RuntimeError("Pool reconstruction failed. Audit stopped.")

    results = []

    for cluster_id, group in pool.groupby("_cluster_key", sort=True):
        texts = [x.strip() for x in group["text"] if x.strip()]
        body = texts[0] if texts else ""

        flags, length, paragraph_count, transitions = inspect_text(body)

        if not texts:
            flags.append("MISSING_TEXT")

        distinct_texts = len(set(texts))
        if distinct_texts > 1:
            flags.append("TEXT_VARIANTS_WITHIN_CLUSTER")

        results.append({
            "cluster_id": cluster_id,
            "F_score": sorted(set(group["final_F"]))[0],
            "events": ",".join(sorted(set(group["event_id"]))),
            "record_ids": ",".join(sorted(set(group["record_id"]))),
            "titles": " || ".join(sorted(set(group["title"]))[:5]),
            "publication_rows": len(group),
            "text_length": length,
            "paragraphs": paragraph_count,
            "low_similarity_transitions": len(transitions),
            "transition_details": str(transitions[:8]),
            "distinct_text_versions": distinct_texts,
            "flags": "; ".join(flags) if flags else "NO_AUTOMATIC_FLAG",
        })

    report = pd.DataFrame(results)
    flagged = report[report["flags"] != "NO_AUTOMATIC_FLAG"]

    print("\n========== AUDIT SUMMARY ==========")
    print("Pool records:", len(pool))
    print("Headline-body inputs:", pool["_input_key"].nunique())
    print("Independent clusters:", len(report))
    print("Flagged clusters:", len(flagged))
    print("Unflagged clusters:", len(report) - len(flagged))

    print("\n========== FLAGGED CLUSTERS ==========")
    if flagged.empty:
        print("No automatic flags. This does not establish that all text is clean.")

    for _, row in flagged.iterrows():
        print("\n----------------------------------------")
        print("Cluster:", row["cluster_id"])
        print("F score:", row["F_score"])
        print("Event(s):", row["events"])
        print("Record IDs:", row["record_ids"])
        print("Title(s):", row["titles"])
        print("Text length:", row["text_length"])
        print("Paragraphs:", row["paragraphs"])
        print("Low-similarity transitions:", row["transition_details"])
        print("Flags:", row["flags"])

    print("\n========== COMPLETE 108-CLUSTER INDEX ==========")
    print(report[[
        "cluster_id", "F_score", "events",
        "record_ids", "text_length", "paragraphs", "flags"
    ]].to_string(index=False))

    print("\nREAD-ONLY AUDIT COMPLETE. No files were written or modified.")
    print("Flags are prompts for manual inspection, not exclusion decisions.")

if __name__ == "__main__":
    main()
