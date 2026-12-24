# Phase 2 v0 — Provenance Record

Generated (UTC): 2026-11-21T06:26:09Z
Generator: `scripts/phase2_v1_step1_provenance_manifest.py`
Manifest: `phase2_v1/00_provenance/phase2_v0_manifest.csv` (SHA-256 `129f42fe4950eede281938e834360105b839721cb8c9f18dddfa05df5f4911b4`)

## Designation

The current Phase 2 materials are designated **Phase 2 v0 (AI-assisted)**.

- All S/F/D scores in the v0 dataset are AI-assisted decisions authorized by the
  researcher. The dataset itself records `human_annotation_claim = NOT_CLAIMED`
  for every record; `human_final_S/F/D` are empty.
- No independent human annotation or inter-annotator reliability exists in v0.
- v0 is preserved unchanged as the historical record. It is intended to be
  superseded by **Phase 2 v1** once independent human annotation and reliability
  assessment are completed. Until then, v0 is the only Phase 2 dataset, and
  it must be described as AI-assisted.

## Primary v0 dataset

| Field | Value |
|---|---|
| Path | `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` |
| Size (bytes) | 6,351,265 |
| SHA-256 | `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7` |
| Git tracked | false |

## Files recorded

Total files: 315. Not tracked by git at generation time: 314.

| Category | Files | Bytes | Git-tracked |
|---|---:|---:|---:|
| phase2_consolidated_package | 5 | 409,048 | 0 |
| phase2_final_release | 13 | 7,568,295 | 0 |
| phase2_reports | 189 | 99,662,212 | 0 |
| phase2_review_batches | 28 | 11,258,680 | 0 |
| phase2_root_files | 8 | 3,401,201 | 0 |
| phase2_scripts | 3 | 69,442 | 0 |
| phase2_upstream_input | 1 | 3,197,720 | 1 |
| phase2_working_data | 68 | 45,754,204 | 0 |

## Verification

Run `python scripts/phase2_v1_step1_provenance_manifest.py --verify`.
It re-hashes every file in scope and reports added, missing or changed files.
Modification times are informational and are not compared.

## Scope note

The manifest covers Phase 2 release files, Phase 2 reports and audit registers,
review batches, working annotation and calibration data, the upstream text
dataset used by Phase 2 (`data/processed/pilot_text_dataset_review_ready.csv`),
and Phase 2 scripts. It does not cover Phase 1 raw collection data, Phase 3
outputs or Phase 4 artifacts.
