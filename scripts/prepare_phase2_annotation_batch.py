from pathlib import Path
import argparse

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = (
    PROJECT_DIR / "data" / "processed" / "pilot_text_dataset_review_ready.csv"
)
DEFAULT_OUTPUT = (
    PROJECT_DIR / "data" / "processed" / "phase2_annotation_batch.csv"
)
EXPECTED_EVENTS = [f"E{number:03d}" for number in range(1, 11)]
DEFAULT_ANNOTATORS = ["annotator_1", "annotator_2", "annotator_3"]
DEFAULT_ANNOTATION_ROUND = "round_1"
DEFAULT_CODEBOOK_VERSION = "draft-0.1"

REQUIRED_COLUMNS = [
    "event_id",
    "title",
    "domain",
    "date",
    "language",
    "url",
    "text",
    "text_length",
    "short_text",
    "duplicate_url",
    "duplicate_text",
    "suspicious_title",
    "needs_review",
    "manual_review_status",
    "manual_review_reason",
    "manually_reviewed",
]

ANNOTATION_COLUMNS = [
    "annotator_id",
    "annotation_round",
    "codebook_version",
    "sensationalism",
    "framing_intensity",
    "structural_distortion",
    "reason_score",
    "confidence",
    "notes",
    "annotation_eligibility_status",
]
RESEARCH_LABEL_COLUMNS = [
    "sensationalism",
    "framing_intensity",
    "structural_distortion",
    "reason_score",
]
PENDING_EXTRACTION_STATUSES = {
    "review_incomplete",
    "review_nonarticle_content",
    "unresolved",
}


def as_bool(value):
    return str(value).strip().lower() in {"true", "1", "yes"}


def eligibility_status(row):
    review_status = str(row["manual_review_status"]).strip().lower()
    if review_status in PENDING_EXTRACTION_STATUSES:
        return "extraction_review_required"

    quality_flags = [
        "short_text",
        "duplicate_url",
        "duplicate_text",
        "suspicious_title",
        "needs_review",
    ]
    if any(as_bool(row[column]) for column in quality_flags):
        return "quality_review_recommended"

    if review_status not in {"", "not_manually_reviewed"}:
        return "quality_review_recommended"

    return "eligible_pending_researcher_confirmation"


def prepare_batch(
    source,
    annotator_ids=DEFAULT_ANNOTATORS,
    annotation_round=DEFAULT_ANNOTATION_ROUND,
    codebook_version=DEFAULT_CODEBOOK_VERSION,
):
    missing = sorted(set(REQUIRED_COLUMNS) - set(source.columns))
    if missing:
        raise ValueError(f"Input dataset is missing required columns: {missing}")

    if not annotator_ids or any(not value.strip() for value in annotator_ids):
        raise ValueError("At least one non-empty annotator ID is required.")
    if len(set(annotator_ids)) != len(annotator_ids):
        raise ValueError("Annotator IDs must be unique.")
    if not annotation_round.strip():
        raise ValueError("Annotation round must not be empty.")
    if not codebook_version.strip():
        raise ValueError("Codebook version must not be empty.")

    source = source.copy()
    source["annotation_eligibility_status"] = source.apply(
        eligibility_status, axis=1
    )
    batches = []
    for annotator_id in annotator_ids:
        annotator_batch = source.copy()
        annotator_batch["annotator_id"] = annotator_id
        annotator_batch["annotation_round"] = annotation_round
        annotator_batch["codebook_version"] = codebook_version
        for column in RESEARCH_LABEL_COLUMNS:
            annotator_batch[column] = ""
        annotator_batch["confidence"] = ""
        annotator_batch["notes"] = ""
        batches.append(annotator_batch)

    result = pd.concat(batches, ignore_index=True)
    return result[REQUIRED_COLUMNS + ANNOTATION_COLUMNS]


def parse_annotators(value):
    annotators = [item.strip() for item in value.split(",")]
    if not annotators or any(not item for item in annotators):
        raise argparse.ArgumentTypeError(
            "Provide comma-separated, non-empty annotator IDs."
        )
    if len(set(annotators)) != len(annotators):
        raise argparse.ArgumentTypeError("Annotator IDs must be unique.")
    return annotators


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Prepare a non-destructive, multi-annotator Phase 2 CSV batch. "
            "Research labels are left blank."
        )
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--annotators",
        type=parse_annotators,
        default=DEFAULT_ANNOTATORS,
        help="Comma-separated annotator IDs (default: three placeholder IDs).",
    )
    parser.add_argument(
        "--annotation-round",
        default=DEFAULT_ANNOTATION_ROUND,
    )
    parser.add_argument(
        "--codebook-version",
        default=DEFAULT_CODEBOOK_VERSION,
    )
    args = parser.parse_args()

    if args.output.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing annotation batch: {args.output}"
        )
    if not args.input.exists():
        raise FileNotFoundError(f"Input dataset is missing: {args.input}")

    source = pd.read_csv(args.input, keep_default_na=False)
    batch = prepare_batch(
        source,
        annotator_ids=args.annotators,
        annotation_round=args.annotation_round,
        codebook_version=args.codebook_version,
    )

    events = set(source["event_id"].astype(str))
    unexpected_events = sorted(events - set(EXPECTED_EVENTS))
    if unexpected_events:
        print("Additional event IDs in source:", ", ".join(unexpected_events))

    print("PHASE 2 ANNOTATION BATCH")
    print("Source records:", len(source))
    print("Annotator IDs:", ", ".join(args.annotators))
    print("Prepared rows:", len(batch))
    print("Annotation round:", args.annotation_round)
    print("Codebook version:", args.codebook_version)
    print("\nSource records per expected event:")
    for event_id in EXPECTED_EVENTS:
        count = int(source["event_id"].astype(str).eq(event_id).sum())
        print(f"{event_id}: {count}")

    for column in RESEARCH_LABEL_COLUMNS + ["confidence", "notes"]:
        if not batch[column].eq("").all():
            raise ValueError(f"Annotation field was unexpectedly populated: {column}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with args.output.open("x", encoding="utf-8-sig", newline="") as output_file:
            batch.to_csv(output_file, index=False)
    except FileExistsError as exc:
        raise FileExistsError(
            f"Refusing to overwrite existing annotation batch: {args.output}"
        ) from exc

    print("\nAnnotation eligibility status counts:")
    print(batch["annotation_eligibility_status"].value_counts().to_string())
    print("\nSaved annotation batch:", args.output)


if __name__ == "__main__":
    main()
