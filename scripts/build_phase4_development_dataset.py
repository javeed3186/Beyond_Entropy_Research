
from pathlib import Path
import argparse
import pandas as pd


# ============================================================
# 1. PATHS AND CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

LABELS_PATH = (
    ROOT
    / "Phase2_Final"
    / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
)

TEXT_PATH = (
    ROOT
    / "data"
    / "processed"
    / "pilot_text_dataset_review_ready.csv"
)

OUTPUT_PATH = (
    ROOT
    / "data"
    / "processed"
    / "phase4_abs_development_e001_e006.csv"
)

EVENTS = {"E001", "E006"}
EXPECTED_RECORDS = 196

SCORES = ["final_S", "final_F", "final_D"]

QUALITY_FIELDS = [
    "short_text",
    "duplicate_url",
    "duplicate_text",
    "suspicious_title",
    "needs_review",
]


# ============================================================
# 2. URL NORMALIZATION
# ============================================================

def normalize_url(series):
    """Normalize URLs for matching without modifying source URLs."""
    return (
        series.astype(str)
        .str.strip()
        .str.lower()
    )


# ============================================================
# 3. LOAD AND VALIDATE INPUT FILES
# ============================================================

def load_inputs():

    for path in [LABELS_PATH, TEXT_PATH]:
        if not path.exists():
            raise FileNotFoundError(
                f"Required input file not found: {path}"
            )

    labels = pd.read_csv(
        LABELS_PATH,
        dtype=str,
        keep_default_na=False
    )

    texts = pd.read_csv(
        TEXT_PATH,
        dtype=str,
        keep_default_na=False
    )

    required_labels = {
        "record_id",
        "event_id",
        "title",
        "domain",
        "url",
        "final_S",
        "final_F",
        "final_D",
        "decision_acceptance_status",
        "final_score_triplet_status",
        "decision_provenance",
        "final_decision_provenance",
        "researcher_approval_status",
        "annotation_eligibility_status",
        "final_scoring_disposition",
    }

    required_texts = {
        "event_id",
        "title",
        "domain",
        "url",
        "text",
    }

    missing_labels = required_labels - set(labels.columns)
    missing_texts = required_texts - set(texts.columns)

    if missing_labels:
        raise ValueError(
            f"Label dataset missing columns: {sorted(missing_labels)}"
        )

    if missing_texts:
        raise ValueError(
            f"Text dataset missing columns: {sorted(missing_texts)}"
        )

    return labels, texts


# ============================================================
# 4. SOURCE DATA INTEGRITY CHECKS
# ============================================================

def validate_source_integrity(labels, texts):

    if labels["record_id"].str.strip().eq("").any():
        raise ValueError("Blank record IDs found.")

    if labels["record_id"].duplicated().any():
        raise ValueError("Duplicate record IDs found.")

    labels["_url_key"] = normalize_url(labels["url"])
    texts["_url_key"] = normalize_url(texts["url"])

    if labels["_url_key"].eq("").any():
        raise ValueError("Blank URLs found in label dataset.")

    if texts["_url_key"].eq("").any():
        raise ValueError("Blank URLs found in text dataset.")

    if labels["_url_key"].duplicated().any():
        raise ValueError("Duplicate URLs found in label dataset.")

    if texts["_url_key"].duplicated().any():
        raise ValueError("Duplicate URLs found in text dataset.")

    label_urls = set(labels["_url_key"])
    text_urls = set(texts["_url_key"])

    if label_urls != text_urls:
        raise ValueError(
            "The complete Phase 2 and text-dataset URL sets differ. "
            f"Label-only: {len(label_urls - text_urls)}; "
            f"Text-only: {len(text_urls - label_urls)}."
        )

    print("\nSOURCE INTEGRITY")
    print("----------------")
    print("Phase 2 records:", len(labels))
    print("Text records:", len(texts))
    print("Matching unique URLs:", len(label_urls))
    print("Duplicate record IDs: 0")
    print("Duplicate URLs: 0")


# ============================================================
# 5. SELECT THE DEVELOPMENT RECORDS
# ============================================================

def select_records(labels):

    selected = labels[
        labels["event_id"].isin(EVENTS)
        & labels["decision_acceptance_status"].str.startswith(
            "USER_ACCEPTED",
            na=False
        )
        & labels["final_score_triplet_status"].eq("complete")
    ].copy()

    if len(selected) != EXPECTED_RECORDS:
        raise ValueError(
            f"Expected {EXPECTED_RECORDS} development records, "
            f"but found {len(selected)}. "
            "Review the event-selection and acceptance rules."
        )

    event_counts = selected["event_id"].value_counts().to_dict()

    expected_event_counts = {
        "E001": 131,
        "E006": 65,
    }

    if event_counts != expected_event_counts:
        raise ValueError(
            "Unexpected event counts. "
            f"Expected {expected_event_counts}; found {event_counts}."
        )

    return selected


# ============================================================
# 6. BUILD THE DEVELOPMENT DATASET
# ============================================================

def build_dataset(labels, texts):

    validate_source_integrity(labels, texts)

    selected = select_records(labels)

    # Rename overlapping quality fields before merging.
    # This preserves the provenance of each source field.

    label_rename = {
        field: f"{field}_label"
        for field in QUALITY_FIELDS
        if field in selected.columns
    }

    text_rename = {
        field: f"{field}_text"
        for field in QUALITY_FIELDS
        if field in texts.columns
    }

    label_data = selected.rename(columns=label_rename).copy()
    text_data = texts.rename(columns=text_rename).copy()

    merged = label_data.merge(
        text_data,
        on="_url_key",
        how="left",
        suffixes=("_label", "_text"),
        validate="one_to_one",
        indicator=True,
    )

    # Every selected label must have exactly one text match.

    if not merged["_merge"].eq("both").all():
        missing = int((merged["_merge"] != "both").sum())
        raise ValueError(
            f"{missing} selected records have no matching article text."
        )

    # Verify event, title and publisher consistency.

    checks = {
        "event_id": "event_id_label",
        "title": "title_label",
        "domain": "domain_label",
    }

    for field, label_column in checks.items():

        text_column = f"{field}_text"

        if label_column not in merged.columns:
            raise ValueError(f"Missing label field: {label_column}")

        if text_column not in merged.columns:
            raise ValueError(f"Missing text field: {text_column}")

        left = (
            merged[label_column]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        right = (
            merged[text_column]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        if not left.equals(right):
            mismatches = int((left != right).sum())

            raise ValueError(
                f"{field} mismatch detected in {mismatches} records."
            )

    # Validate S/F/D score values.

    for score in SCORES:

        numeric = pd.to_numeric(
            merged[score],
            errors="coerce"
        )

        if numeric.isna().any():
            raise ValueError(
                f"Missing or invalid values found in {score}."
            )

        if not numeric.isin([0, 1, 2, 3, 4]).all():
            raise ValueError(
                f"Out-of-range values found in {score}."
            )

        merged[score] = numeric.astype(int)

    # Validate article text.

    if merged["text"].str.strip().eq("").any():
        raise ValueError("Empty article text found.")

    # Remove merge-only helper columns.

    merged = merged.drop(
        columns=["_merge", "_url_key"]
    )

    # --------------------------------------------------------
    # OUTPUT SCHEMA
    # --------------------------------------------------------

    columns = [
        # Record identity
        "record_id",

        # Event and article metadata
        "event_id_label",
        "title_label",
        "domain_label",
        "url_label",
        "date",
        "language",

        # Article text
        "text",
        "text_length",

        # Research labels
        "final_S",
        "final_F",
        "final_D",

        # Label provenance and approval
        "decision_acceptance_status",
        "decision_provenance",
        "final_decision_provenance",
        "researcher_approval_status",
        "final_score_triplet_status",
        "annotation_eligibility_status",
        "final_scoring_disposition",

        # Additional annotation metadata
        "human_annotation_claim",
        "review_method",
        "working_codebook_version",

        # Quality flags from Phase 2 label dataset
        "text_quality_flag",
        "full_text_available",
        "full_text_length",
        "short_text_label",
        "duplicate_url_label",
        "duplicate_text_label",
        "suspicious_title_label",
        "needs_review_label",

        # Quality flags from pilot text dataset
        "short_text_text",
        "duplicate_url_text",
        "duplicate_text_text",
        "suspicious_title_text",
        "needs_review_text",

        # Manual extraction-review metadata
        "manual_review_status",
        "manual_review_reason",
        "manually_reviewed",
    ]

    available = [
        column
        for column in columns
        if column in merged.columns
    ]

    dataset = merged[available].copy()

    # Use standard names for primary metadata.
    dataset = dataset.rename(
        columns={
            "event_id_label": "event_id",
            "title_label": "title",
            "domain_label": "domain",
            "url_label": "url",
        }
    )

    # Verify required output columns survived.

    required_output = {
        "record_id",
        "event_id",
        "title",
        "domain",
        "url",
        "text",
        "final_S",
        "final_F",
        "final_D",
        "decision_acceptance_status",
        "decision_provenance",
        "final_decision_provenance",
    }

    missing_output = required_output - set(dataset.columns)

    if missing_output:
        raise ValueError(
            f"Output dataset missing columns: {sorted(missing_output)}"
        )

    if len(dataset) != EXPECTED_RECORDS:
        raise ValueError(
            "Output record count changed unexpectedly."
        )

    return dataset


# ============================================================
# 7. REPORT DATASET QUALITY
# ============================================================

def report_dataset(dataset, write_mode):

    print("\nPHASE 4 ABS DEVELOPMENT DATASET")
    print("===============================")

    print(
        "Mode:",
        "WRITE" if write_mode else "PREVIEW ONLY"
    )

    print("Total records:", len(dataset))

    print("\nEvent counts:")
    print(
        dataset["event_id"]
        .value_counts()
        .sort_index()
        .to_string()
    )

    for score in SCORES:

        print(f"\n{score} distribution:")

        print(
            dataset[score]
            .value_counts()
            .sort_index()
            .to_string()
        )

    print("\nQUALITY FLAG SUMMARY")
    print("--------------------")

    quality_columns = [
        column
        for column in dataset.columns
        if column in {
            "short_text_label",
            "short_text_text",
            "duplicate_url_label",
            "duplicate_url_text",
            "duplicate_text_label",
            "duplicate_text_text",
            "suspicious_title_label",
            "suspicious_title_text",
            "needs_review_label",
            "needs_review_text",
        }
    ]

    for column in quality_columns:

        flagged = (
            dataset[column]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["true", "1", "yes"])
        )

        print(f"{column}: {int(flagged.sum())}")

    print("\nOUTPUT COLUMNS")
    print("--------------")

    print(", ".join(dataset.columns))

    print("\nPROVENANCE")
    print("----------")
    print(
        "Labels: researcher-accepted AI-assisted proposals."
    )
    print(
        "Independent human annotation: not established."
    )


# ============================================================
# 8. MAIN
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Build the Phase 4 E001/E006 ABS development dataset."
        )
    )

    parser.add_argument(
        "--write",
        action="store_true",
        help=(
            "Save the dataset. "
            "Without this flag, preview only."
        ),
    )

    args = parser.parse_args()

    labels, texts = load_inputs()

    dataset = build_dataset(labels, texts)

    report_dataset(
        dataset,
        write_mode=args.write
    )

    if not args.write:

        print("\nPREVIEW COMPLETE")
        print("----------------")
        print("No output file was written.")
        print("Review the results before using --write.")

        return

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    dataset.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nDATASET SAVED")
    print("-------------")
    print(OUTPUT_PATH)


if __name__ == "__main__":
    main()
