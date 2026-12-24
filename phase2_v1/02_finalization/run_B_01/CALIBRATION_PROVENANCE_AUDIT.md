# Calibration and Provenance Audit — Run B

**Independent inter-annotator reliability is not established.** No reliability statistic (Krippendorff's
α, κ or similar) was calculated in Run B, because no valid independent annotations exist.

## 1. Every judgement source in the repository, classified

| Source file | Records | What it contains | Classification |
|---|---:|---|---|
| `data/processed/phase2_ai_annotation_draft_759.csv` | 759 | S/F/D drafts, `annotation_status = DRAFT - NOT HUMAN ANNOTATION`, codebook 0.2 | **AI-generated proposals** |
| `data/processed/phase2_calibration_ai_draft.csv` | 27 | Calibration drafts, same provenance, codebook 0.2 | **AI-generated proposals** |
| `data/processed/phase2_calibration/phase2_calibration_batch_review.csv` | 27 | `human_S/F/D` columns; status `NOT_YET_REVIEWED` for all 27 | Empty: no judgement |
| `data/processed/phase2_calibration/phase2_calibration_human_rating_worksheet.csv` | 27 | `human_S/F/D` blank for all 27 | Empty: no judgement |
| `data/processed/phase2_calibration/phase2_calibration_human_review_confirmed.csv` (2026-10-25) | 27 | 26 scored, provenance `AI_PROPOSAL_CONFIRMED_BY_USER`; record 19 `PENDING_TEXT_RECOVERY` | **Researcher confirmations of AI proposals** |
| `reports/Phase2/phase2_human_review_decisions_000_029.csv`, `…_030_033.csv` | 34 | Accept/hold decisions on AI proposals ("Explicit conversation decision log") | **Researcher confirmations** |
| `data/processed/phase2_human_annotation/phase2_acceptance_reconciliation_tracker.csv` | 759 | `ACCEPT` for every record; basis "User instructed: accept all batches" | **Batch-level researcher confirmation** |
| `Phase2_Final/…_Calibration_27_Annotations_Consolidated_2026-11-01.xlsx` | 27 | S/F/D with rationales; 26 "User-submitted in this conversation", record 16 "Reconstructed from project conversation summary" | **Researcher judgements, not blind** (made after confirming the AI proposals for the same items); **one reconstructed** |
| `Phase2_Final/Beyond_Entropy_Independent_Annotator_Blind_Packet_27_Records.xlsx` | 27 | Blind packet; 0 of 27 scored | Empty: no independent judgement |
| 26 files in `data/processed/phase2_human_annotation/batches/` | 759 | `human_final_S/F/D` blank in every row | Empty |
| `phase2_v1/01_units/pair_review_sheet_1.xlsx` (round 2) and round 1 | 59 | Near-duplicate judgements, not S/F/D | Not S/F/D annotation; round 1 AI-summary-assisted; round 2 single researcher |

**Truly independent S/F/D judgements: none.**

## 2. The 27 calibration records

Dataset record IDs: 15, 16, 19, 30, 35, 51, 53, 54, 76, 80, 81, 143, 237, 248, 304, 319, 358, 386, 393,
438, 442, 559, 606, 621, 676, 678, 701 (3 per event for 9 events; E004 absent).

Descriptive comparison of the score sources (`CALIBRATION_SCORE_SOURCES_DESCRIPTIVE.csv`): **counts of
identical values only. These are not reliability estimates; the sources are not independent.**

| Comparison | S | F | D |
|---|---|---|---|
| AI draft vs AI proposal confirmed 2026-10-25 | 16/26 | 14/26 | 20/26 |
| Confirmed 2026-10-25 vs researcher 2026-11-01 | 12/26 | 5/26 | 20/26 |
| Researcher 2026-11-01 vs final dataset | 6/25 | 8/25 | 16/25 |
| Confirmed 2026-10-25 vs final dataset | 14/25 | 12/25 | 19/25 |

What this shows, without any reliability claim:

1. The researcher changed some AI drafts when confirming them (e.g. 10 of 26 S values differ).
2. **The confirmed calibration labels were not carried into the final dataset**: the final labels for
   the same articles match the confirmed ones in only 14/25 (S), 12/25 (F) and 19/25 (D). Two different
   "approved" label sets exist for the same records (register A14b).
3. The researcher's own later scores differ strongly from both, especially for F.

## 3. Specific provenance problems

- **Record 19 (dataset record 559, techmoran.com):** the text is corrupted (≈ 50% replacement
  characters) and the record is excluded in v0. Codebook 0.3 §3.7 says it "remains unscored". The
  2026-11-01 workbook nevertheless gives S = 2, F = 2, D = 0, recorded after the live publisher page was
  viewed. That is a judgement from outside the supplied text (§4.1).
- **Record 16 (engadget.com):** its 2026-11-01 scores are reconstructed from a conversation summary, not
  from an original record.
- **Researcher blindness:** the researcher authorized and reviewed AI labels for all 759 records
  (`researcher_approval_status` on every record) and is not blind to any pilot record.

## 4. What can and cannot be calculated

| Candidate data | Usable for reliability? | Reason |
|---|---|---|
| AI draft vs confirmed AI proposal | No | Same proposals, confirmed by the researcher |
| Confirmed (2026-10-25) vs researcher (2026-11-01) | No | Not independent: the researcher saw the AI proposals first |
| Researcher vs final dataset | No | Final labels are AI-assisted; not an independent rater |
| Round 1 vs round 2 pair reviews | No | Not S/F/D; round 2 made after seeing round 1 |
| Duplicate records' labels | No | Same AI process; duplicates are not independent raters |
| Blind packet | No | Empty |

**Independent inter-annotator reliability is not established.** Intra-rater consistency also cannot be
estimated validly: the researcher's two passes are separated by exposure to AI proposals, not by a blind
re-rating.

## 5. Implications for the next study (no decisions taken)

- The 27 calibration records and the 59 reviewed pairs have been seen by the researcher. They are
  suitable as **training or anchor material for external annotators**, not as reliability items rated by
  the researcher.
- In Run A's exploratory allocation, units containing calibration records fall into RELIABILITY (7),
  FINAL_VALIDATION (6), CALIBRATION (1) and unallocated (12). This matters only if the researcher rates
  them; external blind annotators can rate them.
