# Round analysis - CALIBRATION_1 (stratum: all; subset: excluding units in OUTLET_MENTION_UNITS_CALIBRATION_1.csv (sha256 2747e35272c8…))

**PROVISIONAL — SELF-DECLARATION NOT VERIFIED** — calibration analysis only; to be re-confirmed when the declarations are verified.

Input `phase2_v1\09_calibration_round1\analysis_PROVISIONAL_20261124_A4_3dbb6e20\long\CALIBRATION_1_A3_long_PROVISIONAL.csv; phase2_v1\09_calibration_round1\analysis_PROVISIONAL_20261124_A4_3dbb6e20\long\CALIBRATION_1_A4_long_PROVISIONAL.csv` sha256 `fd1c25ed60300e9019f32dcd1bda967c7f7e11632ab55b107912f353cd5b67f5`; codebook draft-0.5; annotators A3, A4; bootstrap 10000 resamples, seed 20261121.

| Construct | Metric | Units | alpha | 95% CI | valid | Decision | Scorability alpha |
|---|---|---|---|---|---|---|---|
| S_head | ordinal | 25 | 0.4851 | -0.0889 - 0.8088 | 10000/10000 | rule A2: FAIL | nan |
| S_body | ordinal | 25 | 0.3084 | -0.0983 - 0.6265 | 10000/10000 | rule A2: FAIL | nan |
| D | ordinal | 25 | 0.1860 | -0.1667 - 0.6525 | 9992/10000 | rule A2: FAIL | nan |
| F1 | nominal | 25 | 0.8429 | 0.5977 - 1.0000 | 10000/10000 | meets 0.667 floor only (descriptive use) | nan |
| F2 | nominal | 25 | 0.4289 | -0.0889 - 0.8056 | 10000/10000 | below 0.667 floor | nan |
| F3 | nominal | 25 | 0.1250 | -0.2250 - 0.6016 | 9996/10000 | below 0.667 floor | nan |
| F4 | nominal | 25 | -0.0652 | -0.1667 - 0.0000 | 9870/10000 | below 0.667 floor | nan |
| F5 | ordinal | 25 | 0.1180 | -0.3611 - 0.5063 | 10000/10000 | below 0.667 floor | nan |

## Disagreements logged

- S_head: 0 (>=2-point or blank-vs-score, all) + 8 of 8 1-point (seed 20261121)
- S_body: 4 (>=2-point or blank-vs-score, all) + 10 of 10 1-point (seed 20261121)
- D: 0 (>=2-point or blank-vs-score, all) + 5 of 5 1-point (seed 20261121)
- F1: 0 (>=2-point or blank-vs-score, all) + 2 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F2: 0 (>=2-point or blank-vs-score, all) + 5 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F3: 0 (>=2-point or blank-vs-score, all) + 6 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F4: 0 (>=2-point or blank-vs-score, all) + 4 binary (all listed, C11) + 0 of 0 1-point (seed 20261121)
- F5: 0 (>=2-point or blank-vs-score, all) + 10 of 12 1-point (seed 20261121)
