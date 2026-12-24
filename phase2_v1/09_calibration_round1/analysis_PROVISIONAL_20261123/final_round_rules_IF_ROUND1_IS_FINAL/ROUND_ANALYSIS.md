# Round analysis - CALIBRATION_1 (stratum: all; subset: all units)

**PROVISIONAL — SELF-DECLARATION NOT VERIFIED** — calibration analysis only; to be re-confirmed when the declarations are verified.

Input `phase2_v1\09_calibration_round1\analysis_PROVISIONAL_20261123\long\CALIBRATION_1_A3_long_PROVISIONAL.csv; phase2_v1\09_calibration_round1\analysis_PROVISIONAL_20261123\long\CALIBRATION_1_A4_long_PROVISIONAL.csv` sha256 `8bc526e6dc8b8864e4024ff3c7651290c6c9aee37fac6b0582ce824fb8fd9f51`; codebook draft-0.5; annotators A3, A4; bootstrap 10000 resamples, seed 20261121.

| Construct | Metric | Units | alpha | 95% CI | valid | Decision | Scorability alpha |
|---|---|---|---|---|---|---|---|
| S_head | ordinal | 40 | 1.0000 | 1.0000 - 1.0000 | 9953/10000 | rule A2: PASS | nan |
| S_body | ordinal | 40 | 1.0000 | 1.0000 - 1.0000 | 10000/10000 | rule A2: PASS | nan |
| D | ordinal | 40 | 1.0000 | 1.0000 - 1.0000 | 6397/10000 | rule A2: PASS | nan |
| F1 | nominal | 40 | 1.0000 | 1.0000 - 1.0000 | 10000/10000 | meets rule A2 | nan |
| F2 | nominal | 40 | 1.0000 | 1.0000 - 1.0000 | 9988/10000 | meets rule A2 | nan |
| F3 | nominal | 40 | 1.0000 | 1.0000 - 1.0000 | 8721/10000 | meets rule A2 | nan |
| F4 | nominal | 40 | 1.0000 | 1.0000 - 1.0000 | 6290/10000 | meets rule A2 | nan |
| F5 | ordinal | 40 | 1.0000 | 1.0000 - 1.0000 | 10000/10000 | meets rule A2 | nan |

## Disagreements logged

- S_head: 0 (>=2-point or blank-vs-score, all) + 0 of 0 1-point (seed 20261121)
- S_body: 0 (>=2-point or blank-vs-score, all) + 0 of 0 1-point (seed 20261121)
- D: 0 (>=2-point or blank-vs-score, all) + 0 of 0 1-point (seed 20261121)
- F1: 0 (>=2-point or blank-vs-score, all) + 0 of 0 1-point (seed 20261121)
- F2: 0 (>=2-point or blank-vs-score, all) + 0 of 0 1-point (seed 20261121)
- F3: 0 (>=2-point or blank-vs-score, all) + 0 of 0 1-point (seed 20261121)
- F4: 0 (>=2-point or blank-vs-score, all) + 0 of 0 1-point (seed 20261121)
- F5: 0 (>=2-point or blank-vs-score, all) + 0 of 0 1-point (seed 20261121)

## F drop rule (final calibration round)

- F1 (nominal): alpha 1.000000 -> RETAINED
- F2 (nominal): alpha 1.000000 -> RETAINED
- F3 (nominal): alpha 1.000000 -> RETAINED
- F4 (nominal): alpha 1.000000 -> RETAINED
- F5 (ordinal): alpha 1.000000 -> RETAINED
- 3 of F2-F4 retained -> F kept

## Quotation fallback (final calibration round)

- S_head: alpha 1.0000, 0 of 0 disagreement units involve quote_affected = YES -> NO FALLBACK (alpha >= 0.667)
- S_body: alpha 1.0000, 0 of 0 disagreement units involve quote_affected = YES -> NO FALLBACK (alpha >= 0.667)
- **Round level (Part B §5.3): NO FALLBACK: the adopted-quotation rule (Part A §2) stays in force**
