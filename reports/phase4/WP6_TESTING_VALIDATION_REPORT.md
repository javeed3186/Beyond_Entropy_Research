# WP6 — Testing and Validation (Phase 4 v1)

## Software tests — 21 of 21 pass
Command: `python -I -B -m unittest discover -s scripts/phase4_abs/tests -v`.
Evidence: `models/phase4_abs_v1/test_evidence/TEST_RUN_OUTPUT_20261122_after_clip_fix.txt`.
The first run (`TEST_RUN_OUTPUT_20261122.txt`) had **1 failure**: headline–body cosine returned 1.0000000000000002
(floating-point rounding, outside [0, 1]). Fixed by clipping in `LexicalAlignment.score`; the pipeline was re-run
(`run_20261122b`); no reported metric changed.

| Area | Tests |
|---|---|
| Unit — formatting | device detection on crafted headline (caps, `!!!`, `?`, urgency, emoji); neutral headline; word boundaries ("livestock" ≠ "live"); invalid inputs (empty, whitespace, None, non-string) |
| Unit — alignment | bounds [0, 1]; identical text = 1; disjoint = 0; lead extraction; empty input refused |
| Composite behaviour | `composite()` raises; `score_article` reports missing components as UNAVAILABLE, no total key; partial component sets |
| Splits / leakage | deterministic cluster folds; no cluster in two folds; leakage detector raises; LOEO refuses a cluster spanning events |
| Units | conflicting and missing labels excluded; representative = lowest record ID |
| Metrics | perfect agreement (accuracy 1, QWK 1); within-one; confusion totals; deterministic bootstrap |
| Classifier | refuses a single-class target; deterministic predictions; refuses empty text |
| I/O | dataset hash refusal; no overwrite of folders or files |
| Definitions | content-cluster ID equals the `reconcile_phase4_labels.py` definition |
| Integration (synthetic) | `evaluate_supervised` end-to-end on SYNTHETIC units (all units predicted, 3 LOEO events, learnable signal) |

## Reproducibility — verified
A third full run into the scratchpad was compared file by file with `run_20261122b`: **25 of 25 files identical**
(including saved models), excluding only the manifest timestamps. No bytecode written to the repository.

## Validation status (methodological)
| Question | Answer |
|---|---|
| Cross-validation performance (cluster-grouped) | reported in WP5, with cluster-bootstrap CIs |
| Held-out (independent test set) performance | **not available**: no untouched test set; CV only, fixed hyperparameters |
| Event generalisation | **fails** for C1, C2 and C3-classifier (LOEO) |
| Content-cluster generalisation | evaluated (grouped CV) |
| Validation against human labels | **none** (no human labels for the corpus; Calibration Round 1 pending) |
| Leakage audit | 0 clusters in multiple folds, 0 duplicate units, 0 cross-event groups (`leakage_audit.json`) |
| Post-hoc selection | avoided: frozen Phase 2 eligibility only |

**No component is validated.** All are EXPERIMENTAL — NOT VALIDATED.
