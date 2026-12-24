# Round analysis - CALIBRATION_1 (stratum: all; subset: all units)

**PROVISIONAL — SELF-DECLARATION NOT VERIFIED** — calibration analysis only; to be re-confirmed when the declarations are verified.

Input `phase2_v1\09_calibration_round1\analysis_PROVISIONAL_20261124_A4_3dbb6e20\long\CALIBRATION_1_A3_long_PROVISIONAL.csv; phase2_v1\09_calibration_round1\analysis_PROVISIONAL_20261124_A4_3dbb6e20\long\CALIBRATION_1_A4_long_PROVISIONAL.csv` sha256 `fd1c25ed60300e9019f32dcd1bda967c7f7e11632ab55b107912f353cd5b67f5`; codebook draft-0.5; annotators A3, A4; bootstrap 10000 resamples, seed 20261121.

| Construct | Metric | Units | alpha | 95% CI | valid | Decision | Scorability alpha |
|---|---|---|---|---|---|---|---|
| S_head | ordinal | 40 | 0.2526 | -0.0985 - 0.5512 | 10000/10000 | rule A2: FAIL | nan |
| S_body | ordinal | 40 | 0.2813 | -0.0351 - 0.5499 | 10000/10000 | rule A2: FAIL | nan |
| D | ordinal | 40 | 0.0971 | -0.1618 - 0.4796 | 10000/10000 | rule A2: FAIL | nan |
| F1 | nominal | 40 | 0.8440 | 0.6435 - 1.0000 | 10000/10000 | meets 0.667 floor only (descriptive use) | nan |
| F2 | nominal | 40 | 0.3371 | -0.0128 - 0.6312 | 10000/10000 | below 0.667 floor | nan |
| F3 | nominal | 40 | 0.1087 | -0.1970 - 0.4337 | 10000/10000 | below 0.667 floor | nan |
| F4 | nominal | 40 | 0.0971 | -0.1618 - 0.4796 | 9999/10000 | below 0.667 floor | nan |
| F5 | ordinal | 40 | 0.2976 | -0.0427 - 0.5889 | 10000/10000 | below 0.667 floor | nan |

## Disagreements logged

- S_head: 1 (>=2-point or blank-vs-score, all) + 10 of 15 1-point (seed 20261121)
- S_body: 6 (>=2-point or blank-vs-score, all) + 10 of 18 1-point (seed 20261121)
- D: 0 (>=2-point or blank-vs-score, all) + 8 of 8 1-point (seed 20261121)
- F1: 0 (>=2-point or blank-vs-score, all) + 3 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F2: 0 (>=2-point or blank-vs-score, all) + 11 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F3: 0 (>=2-point or blank-vs-score, all) + 11 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F4: 0 (>=2-point or blank-vs-score, all) + 8 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F5: 0 (>=2-point or blank-vs-score, all) + 10 of 15 1-point (seed 20261121)

## F drop rule (final calibration round)

- F1 (nominal): alpha 0.843976 -> RETAINED
- F2 (nominal): alpha 0.337147 -> FAILED
- F3 (nominal): alpha 0.108718 -> FAILED
- F4 (nominal): alpha 0.097143 -> FAILED
- F5 (ordinal): alpha 0.297644 -> FAILED
- 0 of F2-F4 retained -> F DROPPED ENTIRELY

## Quotation fallback (final calibration round)

- S_head: alpha 0.2526, 3 of 16 disagreement units involve quote_affected = YES -> NO FALLBACK (share < 1/3)
- S_body: alpha 0.2813, 1 of 24 disagreement units involve quote_affected = YES -> NO FALLBACK (share < 1/3)
- **Round level (Part B §5.3): NO FALLBACK: the adopted-quotation rule (Part A §2) stays in force**
