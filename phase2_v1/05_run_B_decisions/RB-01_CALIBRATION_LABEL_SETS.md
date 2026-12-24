# RB-01 — Calibration label sets (27 records): decision and record

**Decision (research team, 2026-11-21): Option A.** The released Phase 2 v0 dataset
(`Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv`) stays unchanged as the historical
**label-of-record** dataset used for Phase 3 and Phase 4. All four label sets below are preserved unchanged.
No set is overwritten, converted or deleted, and Phase 3/4 are not rerun for this decision.

**None of the four sets is independent human annotation, and none is reliability evidence.** The AI draft
and the final v0 labels are AI-assisted; the 2026-10-25 set is AI proposals confirmed by the researcher;
the 2026-11-01 set was scored by the researcher after seeing the AI proposals (record 16 reconstructed from
a conversation summary; record 559 scored from the live web page). Keeping v0 as label of record
**preserves history only**: it does not resolve the disagreement and does not validate the final dataset.
Under codebook draft-0.5 none of these sets is used as a reference, anchor or training target.

## Documented discrepancy

For **19 of 27** records, at least one of S, F or D in the released v0 dataset differs from the value
the researcher confirmed on 2026-10-25. Identical-value counts (descriptive only, Run B
`CALIBRATION_PROVENANCE_AUDIT.md` §2): confirmed 10-25 vs final v0 — S 14/25, F 12/25, D 19/25. The
cause cannot be determined from the repository.

## All four label sets

Each cell: AI draft / Confirmed 10-25 / Researcher 11-01 / Final v0 (old scales: S 0–4, F intensity 0–4,
D 0–4; — = no value).

| Event | Record | S | F | D | Confirmed 10-25 ≠ final v0 |
|---|---|---|---|---|---|
| E001 | 143 | 1 / 1 / 1 / 1 | 2 / 2 / 1 / 2 | 0 / 0 / 0 / 0 | no |
| E001 | 237 | 2 / 1 / 2 / 1 | 3 / 2 / 2 / 3 | 0 / 1 / 1 / 1 | YES |
| E001 | 248 | 1 / 1 / 1 / 1 | 2 / 2 / 2 / 3 | 0 / 0 / 0 / 0 | YES |
| E002 | 304 | 1 / 1 / 2 / 1 | 2 / 2 / 1 / 1 | 0 / 0 / 1 / 0 | YES |
| E002 | 319 | 0 / 0 / 2 / 1 | 2 / 1 / 2 / 2 | 0 / 0 / 0 / 0 | YES |
| E002 | 358 | 2 / 1 / 3 / 2 | 3 / 2 / 3 / 3 | 1 / 1 / 1 / 2 | YES |
| E003 | 15 | 1 / 0 / 1 / 1 | 3 / 2 / 0 / 2 | 2 / 0 / 0 / 0 | YES |
| E003 | 16 | 1 / 1 / 2 / 1 | 3 / 2 / 1 / 2 | 0 / 1 / 1 / 0 | YES |
| E003 | 386 | 1 / 0 / 1 / 2 | 3 / 2 / 0 / 3 | 2 / 0 / 0 / 2 | YES |
| E005 | 19 | 1 / 0 / 2 / 0 | 2 / 1 / 1 / 1 | 0 / 0 / 0 / 0 | no |
| E005 | 30 | 0 / 0 / 0 / 0 | 2 / 2 / 0 / 2 | 0 / 0 / 0 / 0 | no |
| E005 | 393 | 1 / 1 / 3 / 1 | 3 / 2 / 1 / 1 | 1 / 0 / 2 / 1 | YES |
| E006 | 35 | 0 / 0 / 0 / 1 | 2 / 2 / 0 / 1 | 0 / 0 / 1 / 2 | YES |
| E006 | 438 | 2 / 1 / 1 / 2 | 2 / 2 / 1 / 3 | 0 / 0 / 0 / 0 | YES |
| E006 | 442 | 2 / 1 / 1 / 2 | 2 / 2 / 1 / 3 | 0 / 0 / 0 / 0 | YES |
| E007 | 51 | 2 / 1 / 1 / 2 | 3 / 2 / 1 / 4 | 0 / 0 / 0 / 0 | YES |
| E007 | 53 | 2 / 1 / 2 / 1 | 4 / 3 / 2 / 3 | 0 / 0 / 1 / 0 | no |
| E007 | 54 | 1 / 1 / 1 / 2 | 3 / 3 / 1 / 3 | 0 / 0 / 0 / 0 | YES |
| E008 | 559 | — / — / 2 / — | — / — / 2 / — | — / — / 0 / — | no |
| E008 | 606 | 1 / 1 / 1 / 1 | 3 / 2 / 1 / 2 | 0 / 0 / 0 / 0 | no |
| E008 | 621 | 1 / 1 / 1 / 2 | 3 / 3 / 1 / 3 | 0 / 0 / 0 / 1 | YES |
| E009 | 676 | 1 / 1 / 2 / — | 2 / 2 / 2 / — | 0 / 0 / 1 / — | YES |
| E009 | 678 | 0 / 0 / 1 / 0 | 2 / 2 / 1 / 1 | 0 / 0 / 0 / 0 | YES |
| E009 | 701 | 0 / 0 / 1 / 0 | 1 / 1 / 0 / 1 | 0 / 0 / 0 / 0 | no |
| E010 | 76 | 1 / 1 / 1 / 1 | 3 / 3 / 1 / 1 | 0 / 0 / 0 / 0 | YES |
| E010 | 80 | 2 / 2 / 3 / 2 | 3 / 2 / 2 / 2 | 0 / 2 / 1 / 2 | no |
| E010 | 81 | 2 / 1 / 1 / 2 | 3 / 3 / 1 / 3 | 0 / 0 / 0 / 0 | YES |

Source: `phase2_v1/02_finalization/run_B_01/CALIBRATION_SCORE_SOURCES_DESCRIPTIVE.csv` (SHA-256 `12f73aec4e85fe624c6e3c1b53fc49c8bd77ac90f2c10ee0601f2e0377f18bdc`), which
reads the original files listed in `CALIBRATION_PROVENANCE_AUDIT.md` §1.
