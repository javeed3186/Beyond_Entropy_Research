# Phase 2 Data Provenance

## 1. Original dataset (Phase 2 v0)

| Item | Value |
|---|---|
| File | `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` |
| SHA-256 | `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7` |
| Records | 759 (733 included, 26 excluded); 9 events (E004 absent) |
| Labels | S/F/D, AI-assisted (see Run B) |
| Git | Not tracked (folder is git-ignored) |
| Identical copy | `reports/Phase2/audit/` (same hash) |
| Upstream text | `data/processed/pilot_text_dataset_review_ready.csv` (`6cebb5b0…`); identical normalized text in 758/759 records |

**v0 manifest:** `phase2_v1/00_provenance/phase2_v0_manifest.csv` records 315 Phase 2 v0 files (SHA-256
`5f0d4051…` at creation). Verify it with `scripts/phase2_v1_step1_provenance_manifest.py --verify`.

**Backups:** `phase2_v0_backup_20261121T062615Z.zip` (SHA-256 `1045fdf7…6651ee8`, 317 members) in
`D:\Beyond_Entropy_Backups\phase2_v0\` and `C:\Users\abdul\OneDrive\Beyond_Entropy_Backups\phase2_v0\`.
Restore-tested: 315/315 files match the manifest. An earlier archive from the first attempt
(`…T062502Z`) is redundant but kept.

## 2. Phase 2 v1 lineage

```
Phase 2 v0 dataset ──► Step 1 manifest + backup
        │
        ├─► Step 2 canonical unit table + candidate pairs ──► blind pair review (round 1 AI-assisted; round 2 researcher)
        │                                                       │
        │                       Step 3 read-only audit ◄────────┘
        │                                │
        ├─► Step 4 Strategy F run 01 ◄───┘
        │        │
        │        └─► Run A Strategy F run 02 (length ratio diagnostic) ──► review packets, review-pending dataset,
        │                                                                  sampling frame
        └─► Run B annotation audit (reads v0 labels + run 02 units)
                         │
                         └─► Run C codebook draft-0.4 (proposed), protocols, reliability tool, final validation
```

## 3. Scripts

| Step | Script | SHA-256 (first 16) | Output |
|---|---|---|---|
| 1 | `scripts/phase2_v1_step1_provenance_manifest.py` | `2163f90561c06758` | `phase2_v1/00_provenance/` |
| 1b | `scripts/phase2_v1_step1b_backup.py` | `9df997022b5173d6` | backups (outside repo) |
| 2 | `scripts/phase2_v1_step2_canonical_units.py` | `7a24c5ecff5ff1e7` | `phase2_v1/01_units/` (Step 2 files) |
| 3 | `scripts/phase2_v1_step3_unit_audit_recovered.py` | `765e86ae2c773763` | analysis behind `CANONICAL_UNIT_READ_ONLY_AUDIT.md` |
| 4 | `scripts/phase2_v1_step4_strategy_f_units.py` | `11255b824b9c1fc0` | `phase2_v1/01_units/strategy_f_reproducible_run_01/` |
| A | `scripts/phase2_v1_runA_strategy_f_run02.py` | `9d01d1c93cdddfb1` | `run_A_01/strategy_f_reproducible_run_02/` |
| A | `scripts/phase2_v1_runA_review_package.py` | `f1e97b0741ce3da3` | `run_A_01/{review_packets,review_keys…,analysis,dataset,sampling}/` |
| A | `scripts/phase2_v1_runA_validate.py` | `015abb4c3b1b3008` | `run_A_01/validation/` |
| B | `scripts/phase2_v1_runB_annotation_audit.py` | `5c209318bd6b631f` | `run_B_01/` (generated CSV/JSON) |
| C | `scripts/phase2_v1_runC_krippendorff_alpha.py` | `e7816ba3ad736e7d` | none (tool for the future study) |
| C | `scripts/phase2_v1_runC_final_validation.py` | `aa297e2167fa915c` | `run_C_01/validation/` |

**Step 3 note:** the audit script originally lived only in the session scratchpad. It was copied
byte-for-byte into `scripts/` in Run C. Its hash matches the one recorded in the audit report, and rerunning
it reproduces the report's figures.

## 4. Human inputs (researcher-made, preserved)

| File | Provenance |
|---|---|
| `phase2_v1/01_units/pair_review_sheet_ROUND1_AI_SUMMARY_ASSISTED.xlsx` | Round 1, AI-summary-assisted, team; recovered from the Recycle Bin; historical only |
| `phase2_v1/01_units/pair_review_sheet_1.xlsx` | Round 2, single researcher, no AI (researcher-reported); used for the threshold evidence |
| `phase2_v1/01_units/PAIR_REVIEW_PROVENANCE.md` | Records both rounds |

No other human decision exists in Phase 2 v1. The Run A review workbooks are blank.

## 5. Preservation checks

At each run start, every protected file was hashed and re-checked at the end (Run A 141 files, Run B 570,
Run C 582); none changed. Git HEAD stayed `6cbdadd`, no commit was made, and the only pre-existing tracked
modification (`collect_gdelt.py`) is unrelated and untouched.

## 6. Reproducibility

`scripts/phase2_v1_runC_final_validation.py` reruns Steps 2, 3, 4, Run A and Run B into new folders and
compares them with the stored outputs. In the final run all reproduced (text byte-for-byte, workbooks by cell
content). It also verified all manifests and both backups. Results:
`run_C_01/validation/PHASE2_FINAL_VALIDATION_RESULTS.md`.

Environment: `.venv` (Python 3.14.7; pandas 3.0.6, numpy 2.5.3, scipy 1.18.1, openpyxl 3.1.5, tabulate).
`requirements.txt` was not changed. Note that the Phase 4 environment (`.venv-1`, Python 3.12) differs.
