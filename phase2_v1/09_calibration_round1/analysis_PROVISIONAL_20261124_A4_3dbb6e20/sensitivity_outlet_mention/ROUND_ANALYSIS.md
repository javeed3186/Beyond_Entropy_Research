# Round analysis - CALIBRATION_1 (stratum: all; subset: only units in OUTLET_MENTION_UNITS_CALIBRATION_1.csv (sha256 2747e35272c8…))

**PROVISIONAL — SELF-DECLARATION NOT VERIFIED** — calibration analysis only; to be re-confirmed when the declarations are verified.

Input `phase2_v1\09_calibration_round1\analysis_PROVISIONAL_20261124_A4_3dbb6e20\long\CALIBRATION_1_A3_long_PROVISIONAL.csv; phase2_v1\09_calibration_round1\analysis_PROVISIONAL_20261124_A4_3dbb6e20\long\CALIBRATION_1_A4_long_PROVISIONAL.csv` sha256 `fd1c25ed60300e9019f32dcd1bda967c7f7e11632ab55b107912f353cd5b67f5`; codebook draft-0.5; annotators A3, A4; bootstrap 10000 resamples, seed 20261121.

| Construct | Metric | Units | alpha | 95% CI | valid | Decision | Scorability alpha |
|---|---|---|---|---|---|---|---|
| S_head | ordinal | 15 | -0.1064 | -0.5574 - 0.3556 | 10000/10000 | rule A2: FAIL | nan |
| S_body | ordinal | 15 | 0.1437 | -0.4215 - 0.6160 | 10000/10000 | rule A2: FAIL | nan |
| D | ordinal | 15 | -0.0741 | -0.2083 - 0.0000 | 9646/10000 | rule A2: FAIL | nan |
| F1 | nominal | 15 | 0.8199 | 0.0000 - 1.0000 | 9897/10000 | meets 0.667 floor only (descriptive use) | nan |
| F2 | nominal | 15 | 0.1944 | -0.3426 - 0.6133 | 9999/10000 | below 0.667 floor | nan |
| F3 | nominal | 15 | 0.0994 | -0.3182 - 0.5972 | 9994/10000 | below 0.667 floor | nan |
| F4 | nominal | 15 | 0.1944 | -0.2609 - 0.7680 | 9976/10000 | below 0.667 floor | nan |
| F5 | ordinal | 15 | 0.6133 | 0.0994 - 1.0000 | 10000/10000 | below 0.667 floor | nan |

## Disagreements logged

- S_head: 1 (>=2-point or blank-vs-score, all) + 7 of 7 1-point (seed 20261121)
- S_body: 2 (>=2-point or blank-vs-score, all) + 8 of 8 1-point (seed 20261121)
- D: 0 (>=2-point or blank-vs-score, all) + 3 of 3 1-point (seed 20261121)
- F1: 0 (>=2-point or blank-vs-score, all) + 1 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F2: 0 (>=2-point or blank-vs-score, all) + 6 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F3: 0 (>=2-point or blank-vs-score, all) + 5 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F4: 0 (>=2-point or blank-vs-score, all) + 4 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F5: 0 (>=2-point or blank-vs-score, all) + 3 of 3 1-point (seed 20261121)
