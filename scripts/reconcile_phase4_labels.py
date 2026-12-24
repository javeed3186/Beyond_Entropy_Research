from pathlib import Path
import hashlib
import re
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

LABELS_PATH = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
TEXTS_PATH = ROOT / "data" / "processed" / "pilot_text_dataset_review_ready.csv"
OUTPUT_DIR = ROOT / "data" / "processed" / "phase4_reconciliation"

EXPECTED_RECORDS = 196
EXPECTED_INPUTS = 51
EXPECTED_S_CONFLICTS = 3
EXPECTED_F_CONFLICTS = 4


def normalize(value):
    return re.sub(r"\s+", " ", str(value).lower()).strip()


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def unique_scores(series):
    return sorted(pd.to_numeric(series, errors="raise").unique().tolist())


def main():
    for path in (LABELS_PATH, TEXTS_PATH):
        if not path.exists():
            raise FileNotFoundError(path)

    labels = pd.read_csv(LABELS_PATH, dtype=str).fillna("")
    texts = pd.read_csv(TEXTS_PATH, dtype=str).fillna("")

    required_labels = {
        "record_id", "event_id", "title", "domain", "url",
        "final_S", "final_F", "final_D",
        "decision_acceptance_status", "final_score_triplet_status",
        "decision_provenance"
    }
    required_texts = {"url", "text", "title"}

    missing_labels = required_labels - set(labels.columns)
    missing_texts = required_texts - set(texts.columns)

    if missing_labels:
        raise ValueError(f"Missing label columns: {sorted(missing_labels)}")
    if missing_texts:
        raise ValueError(f"Missing text columns: {sorted(missing_texts)}")

    # Select only the required columns BEFORE merging.
    # Every field has an explicit source-specific name.
    label_columns = [
        "record_id", "event_id", "title", "domain", "url",
        "final_S", "final_F", "final_D",
        "decision_acceptance_status", "final_score_triplet_status",
        "decision_provenance"
    ]

    label_data = labels.loc[:, label_columns].copy().rename(columns={
        "event_id": "label_event_id",
        "title": "label_title",
        "domain": "label_domain",
        "url": "label_url",
        "final_S": "label_final_S",
        "final_F": "label_final_F",
        "final_D": "label_final_D",
    })

    text_data = texts.loc[:, ["url", "title", "text"]].copy().rename(columns={
        "url": "text_url",
        "title": "text_title",
        "text": "article_text",
    })

    pool = label_data[
        label_data["label_event_id"].isin(["E001", "E006"])
        & label_data["decision_acceptance_status"].str.startswith("USER_ACCEPTED")
        & label_data["final_score_triplet_status"].eq("complete")
    ].copy()

    if len(pool) != EXPECTED_RECORDS:
        raise ValueError(
            f"Expected {EXPECTED_RECORDS} source records; found {len(pool)}"
        )

    if pool["record_id"].duplicated().any():
        raise ValueError("Duplicate record IDs detected in selected label records.")

    event_counts = pool["label_event_id"].value_counts().to_dict()
    print("Selected event counts:", event_counts)

    if event_counts.get("E001", 0) != 131 or event_counts.get("E006", 0) != 65:
        raise ValueError(f"Unexpected E001/E006 counts: {event_counts}")

    pool["url_key"] = pool["label_url"].map(
        lambda value: str(value).strip().lower()
    )
    text_data["url_key"] = text_data["text_url"].map(
        lambda value: str(value).strip().lower()
    )

    if pool["url_key"].eq("").any() or text_data["url_key"].eq("").any():
        raise ValueError("Blank URL found.")

    if pool["url_key"].duplicated().any():
        raise ValueError("Duplicate URLs in selected label records.")
    if text_data["url_key"].duplicated().any():
        raise ValueError("Duplicate URLs in text dataset.")

    data = pool.merge(
        text_data[["url_key", "text_title", "article_text"]],
        on="url_key",
        how="left",
        validate="one_to_one",
        indicator=True
    )

    if len(data) != EXPECTED_RECORDS or not data["_merge"].eq("both").all():
        missing_count = int(data["_merge"].ne("both").sum())
        raise ValueError(f"URL matching failed; unmatched records: {missing_count}")

    data.drop(columns="_merge", inplace=True)

    if data["article_text"].astype(str).str.strip().eq("").any():
        raise ValueError("Empty article text detected.")

    title_mismatches = (
        data["label_title"].map(normalize)
        != data["text_title"].map(normalize)
    )
    if title_mismatches.any():
        raise ValueError(
            f"Title mismatches detected: {int(title_mismatches.sum())}"
        )

    for dimension in ("S", "F", "D"):
        column = f"label_final_{dimension}"
        data[column] = pd.to_numeric(data[column], errors="coerce")

        if data[column].isna().any() or not data[column].between(0, 4).all():
            raise ValueError(f"Invalid or missing scores in {column}")

    data["normalized_title"] = data["label_title"].map(normalize)
    data["normalized_text"] = data["article_text"].map(normalize)

    data["content_cluster_id"] = data["normalized_text"].map(
        lambda value: "C_" + digest(value)[:16]
    )

    data["input_group_id"] = data.apply(
        lambda row: "I_" + digest(
            row["normalized_title"] + "\n" + row["normalized_text"]
        )[:16],
        axis=1
    )

    group_rows = []

    for input_id, group in data.groupby("input_group_id", sort=True):
        group = group.sort_values("record_id")

        scores = {
            dimension: unique_scores(group[f"label_final_{dimension}"])
            for dimension in ("S", "F", "D")
        }

        s_ok = len(scores["S"]) == 1
        f_ok = len(scores["F"]) == 1
        d_ok = len(scores["D"]) == 1
        first = group.iloc[0]

        group_rows.append({
            "input_group_id": input_id,
            "content_cluster_id": first["content_cluster_id"],
            "event_ids": " | ".join(sorted(group["label_event_id"].unique())),
            "record_ids": " | ".join(group["record_id"].tolist()),
            "publication_domains": " | ".join(
                sorted(group["label_domain"].unique())
            ),
            "publication_record_count": len(group),
            "title": first["label_title"],
            "text": first["article_text"],
            "decision_provenance": " | ".join(
                sorted(group["decision_provenance"].unique())
            ),
            "S_values_found": " | ".join(map(str, scores["S"])),
            "F_values_found": " | ".join(map(str, scores["F"])),
            "D_values_found": " | ".join(map(str, scores["D"])),
            "S_conflict": not s_ok,
            "F_conflict": not f_ok,
            "D_conflict": not d_ok,
            "final_S": scores["S"][0] if s_ok else None,
            "final_F": scores["F"][0] if f_ok else None,
            "final_D": scores["D"][0] if d_ok else None,
            "S_baseline_eligible": s_ok,
            "F_baseline_eligible": f_ok,
            "D_baseline_eligible": False
        })

    audit = pd.DataFrame(group_rows)

    if len(audit) != EXPECTED_INPUTS:
        raise ValueError(
            f"Expected {EXPECTED_INPUTS} unique inputs; found {len(audit)}"
        )

    s_conflicts = int(audit["S_conflict"].sum())
    f_conflicts = int(audit["F_conflict"].sum())

    if s_conflicts != EXPECTED_S_CONFLICTS:
        raise ValueError(f"Expected 3 S conflicts; found {s_conflicts}")
    if f_conflicts != EXPECTED_F_CONFLICTS:
        raise ValueError(f"Expected 4 F conflicts; found {f_conflicts}")

    s_baseline = audit[audit["S_baseline_eligible"]].copy()
    f_baseline = audit[audit["F_baseline_eligible"]].copy()

    if len(s_baseline) != 48 or len(f_baseline) != 47:
        raise ValueError(
            f"Unexpected candidate counts: S={len(s_baseline)}, F={len(f_baseline)}"
        )

    crosswalk = data[[
        "record_id", "label_event_id", "label_title", "label_domain",
        "label_url", "content_cluster_id", "input_group_id",
        "label_final_S", "label_final_F", "label_final_D",
        "decision_acceptance_status", "decision_provenance"
    ]].merge(
        audit[[
            "input_group_id", "S_conflict", "F_conflict", "D_conflict",
            "S_baseline_eligible", "F_baseline_eligible"
        ]],
        on="input_group_id",
        validate="many_to_one"
    )

    print("\nPHASE 4 CONSERVATIVE RECONCILIATION")
    print("=" * 55)
    print("Source records:", len(data))
    print("Unique headline-body inputs:", len(audit))
    print("Unique content clusters:", audit["content_cluster_id"].nunique())

    print("\nS DIMENSION")
    print("Conflicting groups:", s_conflicts)
    print("Eligible inputs:", len(s_baseline))

    print("\nF DIMENSION")
    print("Conflicting groups:", f_conflicts)
    print("Eligible inputs:", len(f_baseline))

    print("\nD DIMENSION")
    print("Conflicting groups:", int(audit["D_conflict"].sum()))
    print("Baseline modelling: DEFERRED")

    print("\nCONFLICTING INPUT GROUPS")
    for _, row in audit[audit["S_conflict"] | audit["F_conflict"]].iterrows():
        print(
            row["input_group_id"],
            "| IDs:", row["record_ids"],
            "| S:", row["S_values_found"],
            "| F:", row["F_values_found"]
        )

    print("\nValidation passed.")
    print("Original Phase 2 source files were only read.")
    print("No majority voting or score averaging was performed.")

    if "--write" not in sys.argv:
        print("\nPREVIEW ONLY: no output files written.")
        return

    outputs = {
        "phase4_reconciliation_input_groups.csv": audit,
        "phase4_reconciliation_record_crosswalk.csv": crosswalk,
        "phase4_abs_S_baseline_candidate.csv": s_baseline,
        "phase4_abs_F_baseline_candidate.csv": f_baseline
    }

    existing = [OUTPUT_DIR / name for name in outputs if (OUTPUT_DIR / name).exists()]
    if existing:
        raise FileExistsError(
            "Refusing to overwrite existing files: "
            + ", ".join(str(path) for path in existing)
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for filename, frame in outputs.items():
        destination = OUTPUT_DIR / filename
        frame.to_csv(destination, index=False, encoding="utf-8-sig")
        print("SAVED:", destination)


if __name__ == "__main__":
    main()
